<?php
/**
 * Çiğdemle Koçluk — GitHub blog kuyruğu eşitleyicisi (cron, yalnızca CLI).
 *
 * Haftalık bulut görevi yazıları GitHub'daki geçici dala bırakır:
 *   drmustafakocak/altinemlakgokturk-medya @ cigdem-site-tmp / cigdem-blog/queue.json
 * Bu betik birkaç dakikada bir kuyruğu okur, imzayı (HMAC-SHA256) doğrular ve komutları uygular:
 *   draft        → yazıyı TASLAK olarak ekler / taslağı günceller (yayındaki yazıya asla dokunmaz)
 *   publish      → taslağı yayına alır (published_at = veritabanı saati), IndexNow bildirir
 *   delete_draft → yalnızca TASLAK durumundaki yazıyı siler (test temizliği için)
 * Her komut bir kez işlenir (blog_queue_log). Sonuç e-postayla bildirilir ve
 * public_html/blog-queue-status.json dosyasına yazılır.
 */
if (PHP_SAPI !== 'cli') { http_response_code(403); exit("CLI only\n"); }
$root = getenv('APP_PUBLIC_ROOT') ?: dirname(__DIR__) . '/public_html';
if (!is_file($root . '/includes/db.php')) exit("Public root cannot be verified.\n");
require_once $root . '/includes/db.php';
require_once $root . '/includes/functions.php';
require_once $root . '/includes/mailer.php';

const BQ_RAW = 'https://raw.githubusercontent.com/drmustafakocak/altinemlakgokturk-medya/cigdem-site-tmp/cigdem-blog/';
function bqlog(string $s): void { error_log('Blog queue: ' . $s); echo $s, "\n"; }

$cfgPath = getenv('BLOG_QUEUE_CONFIG_PATH') ?: dirname($root) . '/blog-queue.local.php';
$cfg = is_file($cfgPath) ? require $cfgPath : [];
$secret = (string) ($cfg['secret'] ?? '');
if (strlen($secret) < 32) { bqlog('missing_secret'); exit(0); }

$lock = fopen(dirname($root) . '/.blog-queue.lock', 'c');
if (!$lock || !flock($lock, LOCK_EX | LOCK_NB)) exit("Another run is active.\n");

$pdo = db();
if (!$pdo) { bqlog('database_unavailable'); exit(5); }
$pdo->exec("CREATE TABLE IF NOT EXISTS blog_queue_log (cmd_hash CHAR(64) PRIMARY KEY, cmd_id VARCHAR(120) NOT NULL, action VARCHAR(20) NOT NULL, slug VARCHAR(220) NOT NULL, article_id INT UNSIGNED NULL, status VARCHAR(20) NOT NULL, message VARCHAR(500) NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP) DEFAULT CHARSET=utf8mb4");

function bq_get(string $url, int $max = 15728640): ?string {
    $c = curl_init($url);
    curl_setopt_array($c, [CURLOPT_RETURNTRANSFER => true, CURLOPT_FOLLOWLOCATION => false, CURLOPT_TIMEOUT => 25, CURLOPT_USERAGENT => 'cigdemlekocluk-blog-queue/1.0', CURLOPT_HTTPHEADER => ['Cache-Control: no-cache']]);
    $out = curl_exec($c); $code = (int) curl_getinfo($c, CURLINFO_HTTP_CODE); curl_close($c);
    if ($code !== 200 || !is_string($out) || strlen($out) > $max) return null;
    return $out;
}
function bq_save_cover(string $bytes): ?string {
    $tmp = tempnam(sys_get_temp_dir(), 'bq'); file_put_contents($tmp, $bytes);
    $mime = (new finfo(FILEINFO_MIME_TYPE))->file($tmp); $info = @getimagesize($tmp);
    $ext = ['image/webp' => 'webp', 'image/jpeg' => 'jpg', 'image/png' => 'png'][$mime] ?? null;
    if (!$ext || !$info || $info[0] < 600 || $info[0] > 4000) { @unlink($tmp); return null; }
    $dir = dirname(__DIR__) . '/public_html/uploads/';
    $name = date('YmdHis') . '-' . bin2hex(random_bytes(4)) . '.' . $ext;
    $ok = @rename($tmp, $dir . $name) || (@copy($tmp, $dir . $name) && @unlink($tmp));
    if (!$ok) return null;
    @chmod($dir . $name, 0644);
    return '/uploads/' . $name;
}
function bq_mail(string $subject, string $html): void {
    $c = smtp_config(); $host = trim((string) ($c['host'] ?? '')); $user = trim((string) ($c['username'] ?? '')); $pass = (string) ($c['password'] ?? ''); $from = trim((string) ($c['from_email'] ?? ''));
    $to = smtp_safe_recipients();
    if ($host === '' || $pass === '' || !filter_var($from, FILTER_VALIDATE_EMAIL) || !$to) return;
    try {
        $m = new PHPMailer\PHPMailer\PHPMailer(true); $m->isSMTP(); $m->Host = $host; $m->Port = (int) ($c['port'] ?? 465); $m->SMTPAuth = true; $m->Username = $user; $m->Password = $pass;
        $m->SMTPSecure = strtolower((string) ($c['encryption'] ?? 'ssl')) === 'ssl' ? PHPMailer\PHPMailer\PHPMailer::ENCRYPTION_SMTPS : PHPMailer\PHPMailer\PHPMailer::ENCRYPTION_STARTTLS;
        $m->Timeout = 10; $m->SMTPAutoTLS = false; $m->CharSet = 'UTF-8'; $m->setFrom($from, 'Çiğdemle Koçluk');
        foreach ($to as $r) $m->addAddress($r);
        $m->isHTML(true); $m->Subject = $subject; $m->Body = '<!doctype html><html><body style="font-family:Arial,sans-serif;color:#2B2621;line-height:1.5">' . $html . '</body></html>'; $m->AltBody = trim(strip_tags(str_replace(['<br>', '</p>'], "\n", $html)));
        $m->send();
    } catch (Throwable $e) { error_log('Blog queue mail failed safely.'); }
}

$raw = bq_get(BQ_RAW . 'queue.json?t=' . time(), 2097152);
if ($raw === null) { bqlog('no_queue'); exit(0); }
$queue = json_decode($raw, true);
if (!is_array($queue) || !is_array($queue['commands'] ?? null)) { bqlog('bad_queue'); exit(0); }

$results = [];
foreach (array_slice($queue['commands'], 0, 10) as $cmd) {
    if (!is_array($cmd) || !isset($cmd['payload'], $cmd['sig']) || !is_string($cmd['payload'])) continue;
    $hash = hash('sha256', $cmd['payload']);
    if (!hash_equals(hash_hmac('sha256', $cmd['payload'], $secret), (string) $cmd['sig'])) { bqlog('bad_signature ' . substr($hash, 0, 8)); continue; }
    $seen = $pdo->prepare('SELECT status FROM blog_queue_log WHERE cmd_hash=?'); $seen->execute([$hash]);
    if ($seen->fetchColumn()) continue;
    $p = json_decode($cmd['payload'], true);
    $action = (string) ($p['action'] ?? ''); $slug = slugify((string) ($p['slug'] ?? '')); $cid = substr((string) ($p['id'] ?? $hash), 0, 120);
    $status = 'failed'; $msg = ''; $aid = null;
    try {
        if ($slug === '' || !in_array($action, ['draft', 'publish', 'delete_draft'], true)) throw new RuntimeException('invalid_command');
        $q = $pdo->prepare('SELECT id, status, cover_image, title FROM articles WHERE slug=?'); $q->execute([$slug]); $cur = $q->fetch() ?: null;
        if ($action === 'draft') {
            if ($cur && $cur['status'] === 'published') throw new RuntimeException('already_published');
            $title = trim((string) ($p['title'] ?? '')); $body = (string) ($p['body'] ?? '');
            if ($body === '' && !empty($p['body_file'])) $body = (string) bq_get(BQ_RAW . rawurlencode((string) $p['body_file']) . '?t=' . time(), 400000);
            if ($title === '' || mb_strlen($title) > 220 || trim($body) === '' || strlen($body) > 300000) throw new RuntimeException('field_limits');
            $cover = $cur['cover_image'] ?? null;
            if (!empty($p['cover_file'])) {
                $bytes = bq_get(BQ_RAW . rawurlencode((string) $p['cover_file']) . '?t=' . time());
                $saved = $bytes ? bq_save_cover($bytes) : null;
                if (!$saved) throw new RuntimeException('cover_failed');
                $cover = $saved;
            }
            $vals = [$title, $slug, trim((string) ($p['excerpt'] ?? '')), sanitize_html($body), mb_substr(trim((string) ($p['category'] ?? '')), 0, 120), mb_substr(trim((string) ($p['meta_title'] ?? '')), 0, 220), mb_substr(trim((string) ($p['meta_description'] ?? '')), 0, 320), $cover, mb_substr(trim((string) ($p['cover_alt'] ?? '')), 0, 300)];
            if ($cur) { $pdo->prepare("UPDATE articles SET title=?, slug=?, excerpt=?, body=?, category=?, status='draft', meta_title=?, meta_description=?, published_at=NULL, cover_image=?, cover_alt=? WHERE id=?")->execute(array_merge($vals, [(int) $cur['id']])); $aid = (int) $cur['id']; }
            else { $pdo->prepare("INSERT INTO articles (title, slug, excerpt, body, category, status, meta_title, meta_description, published_at, cover_image, cover_alt) VALUES (?,?,?,?,?,'draft',?,?,NULL,?,?)")->execute($vals); $aid = (int) $pdo->lastInsertId(); }
            $status = 'draft_saved'; $msg = $title;
            bq_mail('Blog taslağı hazır: ' . $title, '<h2>Taslak panelde hazır</h2><p><b>' . e($title) . '</b></p><p>' . e((string) ($p['excerpt'] ?? '')) . '</p><p>Panelde gör: <a href="' . SITE_URL . '/admin/?p=article&id=' . $aid . '">' . SITE_URL . '/admin/?p=article&id=' . $aid . '</a></p><p>Onay için Claude\'daki haftalık blog sohbetine "onay" yazman yeterli.</p>');
        } elseif ($action === 'publish') {
            if (!$cur) throw new RuntimeException('not_found');
            $aid = (int) $cur['id'];
            if ($cur['status'] !== 'published') {
                $pdo->prepare("UPDATE articles SET status='published', published_at=NOW() WHERE id=?")->execute([$aid]);
                indexnow_ping([url('/yazilar/' . $slug), url('/yazilar'), url('/')]);
                bq_mail('Blog yazısı yayında: ' . $cur['title'], '<h2>Yazı yayında ✓</h2><p><a href="' . SITE_URL . '/yazilar/' . $slug . '">' . SITE_URL . '/yazilar/' . $slug . '</a></p><p>Bing ve Yandex\'e IndexNow ile bildirildi.</p>');
            }
            $status = 'published'; $msg = (string) $cur['title'];
        } else {
            if (!$cur) { $status = 'deleted'; $msg = 'yok'; }
            elseif ($cur['status'] !== 'draft') throw new RuntimeException('not_a_draft');
            else { $pdo->prepare("DELETE FROM articles WHERE id=? AND status='draft'")->execute([(int) $cur['id']]); $aid = (int) $cur['id']; $status = 'deleted'; $msg = (string) $cur['title']; }
        }
        if (function_exists('setting_set')) setting_set('site_updated', date('c'));
    } catch (Throwable $e) { $status = 'failed'; $msg = $e->getMessage(); }
    $pdo->prepare('INSERT INTO blog_queue_log (cmd_hash, cmd_id, action, slug, article_id, status, message) VALUES (?,?,?,?,?,?,?)')->execute([$hash, $cid, $action, $slug, $aid, $status, mb_substr($msg, 0, 500)]);
    $results[] = compact('cid', 'action', 'slug', 'status', 'msg');
    bqlog("$cid $action $slug → $status " . ($status === 'failed' ? $msg : ''));
    if ($status === 'failed') bq_mail('Blog kuyruğu hatası: ' . $slug, '<p>Komut: ' . e($action) . ' · ' . e($slug) . '</p><p>Hata: ' . e($msg) . '</p>');
}

// Son 20 sonucu herkese açık, kişisel veri içermeyen bir durum dosyasına yaz
$rows = $pdo->query('SELECT cmd_id, action, slug, status, created_at FROM blog_queue_log ORDER BY created_at DESC LIMIT 20')->fetchAll();
@file_put_contents($root . '/blog-queue-status.json', json_encode(['checked_at' => gmdate('c'), 'log' => $rows], JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
flock($lock, LOCK_UN); fclose($lock);
