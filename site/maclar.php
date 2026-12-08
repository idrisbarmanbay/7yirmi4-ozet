<?php
declare(strict_types=1);

/* Maç Saatleri: GitHub deposundaki (OZET_DEPO) maclar/program.json dosyasından çekilir, sunucuda maclar/program.json olarak saklanır.
 * program.json: {"guncelleme": "...", "maclar": [{"t":"YYYY-AA-GG","s":"SS:DD","lig":"…","ev":"…","dep":"…","kanal":"…"}], "seo": "<h2>…", "sss": [["soru","cevap"]]}
 * İsteğe bağlı alanlar: "skor":"2-1", "durum":"canli"|"bitti", "dk":"62'" — skor varsa skor gösterilir, maç gün bitene kadar listede kalır.
 * Site en çok OZET_ESITLE_SN saniyede bir yeni sürüme bakar. Skorsuz oynanmış maçlar (başlama + 2 saat) listeden düşer. */

function maclar_dosyasi(): string { return KOK . '/maclar/program.json'; }

function maclar_esitle(): void {
    try {
        if (time() - (int) depo_meta('maclar_son') < OZET_ESITLE_SN) return;
        depo_meta_yaz('maclar_son', (string) time());
        $url = 'https://raw.githubusercontent.com/' . OZET_DEPO . '/main/maclar/program.json?t=' . time();
        $g = indir(['p' => $url]);
        $ham = $g['p'] ?? '';
        $j = json_decode($ham, true);
        if (!is_array($j) || !is_array($j['maclar'] ?? null) || strlen($ham) > 500000) return;
        $kl = dirname(maclar_dosyasi());
        if (!is_dir($kl)) @mkdir($kl, 0755, true);
        @file_put_contents(maclar_dosyasi(), $ham, LOCK_EX);
        maclar_arsiv_esitle();
    } catch (Throwable $x) { depo_hata($x); }
}

/* ---- Haftalık sonuç arşivi ----
 * GitHub: maclar/arsiv/index.json {"haftalar": {"2026-W49": "sürüm"}} ve maclar/arsiv/2026-W49.json {"maclar": [...]}.
 * Sunucuda maclar/arsiv/ altında saklanır; MACLAR_ARSIV_YIL yıldan eski haftalar gösterilmez ve silinir. */
const MACLAR_ARSIV_YIL = 5;

function maclar_arsiv_klasor(): string { return KOK . '/maclar/arsiv'; }

function maclar_arsiv_esitle(): void {
    $url = 'https://raw.githubusercontent.com/' . OZET_DEPO . '/main/maclar/arsiv/';
    $g = indir(['i' => $url . 'index.json?t=' . time()]);
    $uzak = json_decode((string) ($g['i'] ?? ''), true);
    if (!is_array($uzak['haftalar'] ?? null)) return;
    $kl = maclar_arsiv_klasor();
    if (!is_dir($kl)) @mkdir($kl, 0755, true);
    $yerel = json_decode((string) @file_get_contents($kl . '/index.json'), true);
    $yerel = is_array($yerel['haftalar'] ?? null) ? $yerel['haftalar'] : [];
    $sinir = (new DateTime('now', new DateTimeZone('Europe/Istanbul')))->modify('-' . MACLAR_ARSIV_YIL . ' years')->format('o-\WW');
    $iste = [];
    foreach ($uzak['haftalar'] as $h => $v) {
        if (!preg_match('~^\d{4}-W\d{2}$~', (string) $h) || $h < $sinir) continue;
        if (($yerel[$h] ?? null) !== $v || !is_file("$kl/$h.json")) $iste[$h] = $url . $h . '.json?v=' . rawurlencode((string) $v);
        if (count($iste) >= 12) break;
    }
    if ($iste) {
        foreach (indir($iste) as $h => $ham) {
            $j = json_decode((string) $ham, true);
            if (is_array($j['maclar'] ?? null) && strlen((string) $ham) < 600000) { @file_put_contents("$kl/$h.json", $ham, LOCK_EX); $yerel[$h] = $uzak['haftalar'][$h]; }
        }
    }
    foreach (array_keys($yerel) as $h) if ($h < $sinir || !isset($uzak['haftalar'][$h])) { @unlink("$kl/$h.json"); unset($yerel[$h]); }
    krsort($yerel);
    @file_put_contents($kl . '/index.json', json_encode(['haftalar' => $yerel], JSON_UNESCAPED_UNICODE), LOCK_EX);
}

/** Arşivdeki haftalar, yeniden eskiye. */
function maclar_haftalar(): array {
    $j = json_decode((string) @file_get_contents(maclar_arsiv_klasor() . '/index.json'), true);
    $l = array_keys(is_array($j['haftalar'] ?? null) ? $j['haftalar'] : []);
    rsort($l);
    return array_values(array_filter($l, fn($h) => is_file(maclar_arsiv_klasor() . "/$h.json")));
}

/** "2026-W49" → [Pazartesi, Pazar] DateTime */
function maclar_hafta_aralik(string $h): ?array {
    if (!preg_match('~^(\d{4})-W(\d{2})$~', $h, $m)) return null;
    $z = new DateTimeZone('Europe/Istanbul');
    $a = (new DateTime('now', $z))->setISODate((int) $m[1], (int) $m[2], 1)->setTime(0, 0);
    return [$a, (clone $a)->modify('+6 days')];
}

/** "30 Kasım – 6 Aralık 2026" */
function maclar_hafta_ad(string $h): string {
    $r = maclar_hafta_aralik($h);
    if (!$r) return $h;
    $ay = ['', 'Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık'];
    [$a, $b] = $r;
    $sol = (int) $a->format('j') . ($a->format('n') !== $b->format('n') ? ' ' . $ay[(int) $a->format('n')] : '') . ($a->format('Y') !== $b->format('Y') ? ' ' . $a->format('Y') : '');
    return $sol . ' – ' . (int) $b->format('j') . ' ' . $ay[(int) $b->format('n')] . ' ' . $b->format('Y');
}

function maclar_yukle(): array {
    $j = json_decode((string) @file_get_contents(maclar_dosyasi()), true);
    return is_array($j) ? $j : ['maclar' => [], 'seo' => '', 'sss' => []];
}

/* ---- Canlı skor (isteğe bağlı) ----
 * app/skor-anahtar.txt dosyasında API-Football (api-sports.io) anahtarı varsa günün tüm maçları tek istekle çekilir,
 * maclar/canli.json'da saklanır. Yalnızca maç saatlerinde ve en sık MACLAR_SKOR_SN saniyede bir istek atılır
 * (ücretsiz plan günde 100 istek). Anahtar yoksa yalnızca program.json'daki elle girilen skorlar gösterilir. */
const MACLAR_SKOR_SN = 480;

function maclar_ad(string $s): string {
    $s = mb_strtolower($s, 'UTF-8');
    $s = strtr($s, ['ı' => 'i', 'i̇' => 'i', 'ş' => 's', 'ç' => 'c', 'ğ' => 'g', 'ü' => 'u', 'ö' => 'o', 'é' => 'e', 'è' => 'e', 'á' => 'a', 'ã' => 'a', 'à' => 'a', 'í' => 'i', 'ó' => 'o', 'ø' => 'o', 'ñ' => 'n', 'ä' => 'a', 'ß' => 'ss']);
    $s = (string) preg_replace('~[^a-z0-9 ]+~', ' ', $s);
    $t = array_filter(explode(' ', $s), fn($w) => strlen($w) >= 4 && !in_array($w, ['spor', 'club', 'kulubu', 'futbol', 'real', 'sportif', 'faaliyetler', 'football'], true));
    return ' ' . implode(' ', $t) . ' ';
}

function maclar_benzer(string $a, string $b): bool {
    $b = maclar_ad($b);
    foreach (explode(' ', trim(maclar_ad($a))) as $w) if ($w !== '' && str_contains($b, ' ' . $w . ' ')) return true;
    return false;
}

/** Günün API skorları (anahtar yoksa boş dizi). $bugunBaslar: bugünkü maçların başlama zamanları (unix). */
function maclar_canli(array $bugunBaslar): array {
    $anahtarDosya = KOK . '/app/skor-anahtar.txt';
    if (!is_file($anahtarDosya) || !$bugunBaslar) return [];
    $cache = KOK . '/maclar/canli.json';
    $c = json_decode((string) @file_get_contents($cache), true);
    $c = is_array($c) ? $c : [];
    $bugun = (new DateTime('now', new DateTimeZone('Europe/Istanbul')))->format('Y-m-d');
    $simdi = time();
    $aktif = false;
    foreach ($bugunBaslar as $b) if ($simdi >= $b - 300 && $simdi <= $b + 9000) { $aktif = true; break; }
    $eski = ($c['g'] ?? '') !== $bugun;
    if (($aktif || $eski) && $simdi - (int) ($c['z'] ?? 0) >= MACLAR_SKOR_SN) {
        $c['z'] = $simdi;
        @file_put_contents($cache, json_encode($c, JSON_UNESCAPED_UNICODE), LOCK_EX); // aynı anda gelen ziyaretçiler ikinci istek atmasın
        try {
            $ch = curl_init('https://v3.football.api-sports.io/fixtures?date=' . $bugun . '&timezone=Europe%2FIstanbul');
            curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 6,
                CURLOPT_HTTPHEADER => ['x-apisports-key: ' . trim((string) file_get_contents($anahtarDosya))]]);
            $j = json_decode((string) curl_exec($ch), true);
            if (is_array($j['response'] ?? null)) {
                $l = [];
                foreach ($j['response'] as $f) {
                    $l[] = ['ts' => (int) ($f['fixture']['timestamp'] ?? 0), 'ev' => (string) ($f['teams']['home']['name'] ?? ''), 'dep' => (string) ($f['teams']['away']['name'] ?? ''),
                        'd' => (string) ($f['fixture']['status']['short'] ?? ''), 'dk' => $f['fixture']['status']['elapsed'] ?? null,
                        'g1' => $f['goals']['home'] ?? null, 'g2' => $f['goals']['away'] ?? null];
                }
                $c = ['z' => $simdi, 'g' => $bugun, 'maclar' => $l];
                @file_put_contents($cache, json_encode($c, JSON_UNESCAPED_UNICODE), LOCK_EX);
            }
        } catch (Throwable $x) { depo_hata($x); }
    }
    return ($c['g'] ?? '') === $bugun && is_array($c['maclar'] ?? null) ? $c['maclar'] : [];
}

/** API'den eşleşen maç varsa skor/durum/dakikayı maça yazar. İki takım da tutarsa kesin; tek takım tutuyorsa yalnızca o saatte tek aday varsa kabul edilir. */
function maclar_skor_uygula(array $m, int $bas, array $canli): array {
    $en = null; $enP = 0; $tekler = 0;
    foreach ($canli as $f) {
        if (abs((int) $f['ts'] - $bas) > 900) continue;
        $p = (maclar_benzer($m['ev'], $f['ev']) ? 1 : 0) + (maclar_benzer($m['dep'], $f['dep']) ? 1 : 0);
        if ($p === 1) $tekler++;
        if ($p > $enP) { $enP = $p; $en = $f; }
    }
    if (!$en || ($enP === 1 && $tekler > 1)) return $m;
    $f = $en; $d = (string) $f['d'];
    if ($d === 'PST') { $m['durum'] = 'ertelendi'; return $m; }
    if (in_array($d, ['NS', 'TBD', 'CANC'], true) || $f['g1'] === null) return $m;
    $m['skor'] = $f['g1'] . '-' . $f['g2'];
    if (in_array($d, ['FT', 'AET', 'PEN', 'AWD', 'WO'], true)) { $m['durum'] = 'bitti'; unset($m['dk']); }
    else { $m['durum'] = 'canli'; $m['dk'] = $d === 'HT' ? 'İY' : ($f['dk'] !== null ? $f['dk'] . "'" : ''); }
    return $m;
}

/** Bir haftanın sonuç sayfası. */
function maclar_arsiv_html(string $hafta, string $lig = ''): string {
    $e = fn($s) => htmlspecialchars((string) $s, ENT_QUOTES, 'UTF-8');
    $hl = maclar_haftalar();
    $j = in_array($hafta, $hl, true) ? json_decode((string) @file_get_contents(maclar_arsiv_klasor() . "/$hafta.json"), true) : null;
    $h = '<section class="maclar">';
    $h .= '<h1>Maç Sonuçları: ' . $e(maclar_hafta_ad($hafta)) . '</h1>';
    if ($hl) {
        $h .= '<div class="maclar-arsiv maclar-arsiv-ust"><h2>Tüm haftalar</h2><nav><a class="maclar-guncel" href="?k=maclar">Güncel maç saatleri →</a>';
        foreach ($hl as $hf) $h .= '<a href="?k=maclar&amp;h=' . $e($hf) . '"' . ($hf === $hafta ? ' class="secili"' : '') . '>' . $e(maclar_hafta_ad($hf)) . '</a>';
        $h .= '</nav></div>';
    }
    if (!is_array($j['maclar'] ?? null)) return $h . '<p>Bu haftaya ait sonuç bulunamadı.</p></section>';
    $gunler = []; $ligler = [];
    foreach ($j['maclar'] as $m) {
        if (!is_array($m) || !preg_match('~^\d{4}-\d{2}-\d{2}$~', (string) ($m['t'] ?? ''))) continue;
        $ligler[(string) $m['lig']] = true;
        if ($lig !== '' && $m['lig'] !== $lig) continue;
        $gunler[$m['t']][] = $m;
    }
    ksort($gunler);
    $h .= '<p class="maclar-giris">Süper Lig, Avrupa\'nın büyük ligleri ve UEFA kupalarında bu hafta oynanan maçların sonuçları.</p>';
    $h .= '<nav class="maclar-lig"><a href="?k=maclar&amp;h=' . $e($hafta) . '"' . ($lig === '' ? ' class="secili"' : '') . '>Tümü</a>';
    foreach (array_keys($ligler) as $l) $h .= '<a href="?k=maclar&amp;h=' . $e($hafta) . '&amp;lig=' . rawurlencode($l) . '"' . ($l === $lig ? ' class="secili"' : '') . '>' . $e($l) . '</a>';
    $h .= '</nav>';
    foreach ($gunler as $t => $ms) {
        usort($ms, fn($a, $b) => [$a['s'] ?? '', $a['lig']] <=> [$b['s'] ?? '', $b['lig']]);
        $h .= '<h2 class="maclar-gun">' . maclar_gun($t) . '</h2><table class="maclar-tablo"><thead><tr><th>Saat</th><th>Maç</th><th>Lig</th><th>Kanal</th></tr></thead><tbody>';
        foreach ($ms as $m) {
            $skor = trim((string) ($m['skor'] ?? ''));
            $ert = ($m['durum'] ?? '') === 'ertelendi';
            $orta = $skor !== '' ? ' <span class="skor">' . $e(str_replace('-', ' – ', $skor)) . '</span> ' : ' – ';
            $etiket = $ert ? ' <b class="ms">ERT.</b>' : ($skor !== '' ? ' <b class="ms">MS</b>' : '');
            $h .= '<tr class="mac-bitti"><td class="saat">' . $e($m['s'] ?? '') . $etiket . '</td><td class="mac">' . $e($m['ev'] ?? '') . $orta . $e($m['dep'] ?? '')
                . '</td><td class="lig">' . $e($m['lig']) . '</td><td class="kanal">' . $e($m['kanal'] ?? '') . '</td></tr>';
        }
        $h .= '</tbody></table>';
    }
    $i = array_search($hafta, $hl, true);
    $h .= '<nav class="maclar-sayfa">';
    if ($i !== false && isset($hl[$i + 1])) $h .= '<a href="?k=maclar&amp;h=' . $e($hl[$i + 1]) . '">← ' . $e(maclar_hafta_ad($hl[$i + 1])) . '</a>';
    if ($i !== false && $i > 0) $h .= '<a href="?k=maclar&amp;h=' . $e($hl[$i - 1]) . '">' . $e(maclar_hafta_ad($hl[$i - 1])) . ' →</a>';
    $h .= '</nav>';
    return $h . '</section>';
}

/** Gün başlığı: "Bugün · 5 Aralık Cumartesi" */
function maclar_gun(string $t): string {
    $ay = ['', 'Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık'];
    $gun = ['Pazar', 'Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi'];
    $z = new DateTimeZone('Europe/Istanbul');
    $d = DateTime::createFromFormat('!Y-m-d', $t, $z);
    if (!$d) return htmlspecialchars($t);
    $bugun = new DateTime('today', $z);
    $fark = (int) $bugun->diff($d)->format('%r%a');
    $on = $fark === 0 ? 'Bugün · ' : ($fark === 1 ? 'Yarın · ' : ($fark === -1 ? 'Dün · ' : ''));
    return $on . (int) $d->format('j') . ' ' . $ay[(int) $d->format('n')] . ' ' . $gun[(int) $d->format('w')];
}

/** Maç Saatleri sayfasının gövdesi (HTML). $lig verilirse yalnızca o lig. */
function maclar_html(string $lig = '', string $hafta = ''): string {
    if ($hafta !== '') return maclar_arsiv_html($hafta, $lig);
    $j = maclar_yukle();
    $z = new DateTimeZone('Europe/Istanbul');
    $simdi = new DateTime('now', $z);
    $gunler = [];
    $ligler = [];
    $bugunStr = $simdi->format('Y-m-d');
    $baslar = [];
    foreach ($j['maclar'] as $m) {
        if (is_array($m) && ($m['t'] ?? '') === $bugunStr && ($b = DateTime::createFromFormat('Y-m-d H:i', $bugunStr . ' ' . ($m['s'] ?? ''), $z))) $baslar[] = $b->getTimestamp();
    }
    $canli = maclar_canli($baslar);
    foreach ($j['maclar'] as $m) {
        if (!is_array($m) || !preg_match('~^\d{4}-\d{2}-\d{2}$~', (string) ($m['t'] ?? '')) || !preg_match('~^\d{2}:\d{2}$~', (string) ($m['s'] ?? ''))) continue;
        $bas = DateTime::createFromFormat('Y-m-d H:i', $m['t'] . ' ' . $m['s'], $z);
        if (!$bas) continue;
        if ($canli && $m['t'] === $bugunStr) $m = maclar_skor_uygula($m, $bas->getTimestamp(), $canli);
        $skorlu = trim((string) ($m['skor'] ?? '')) !== '';
        // Skoru girilmiş maçlar gün bitene kadar listede kalır; diğerleri başlama + 2 saatte düşer.
        if ($skorlu ? $m['t'] < $simdi->format('Y-m-d') : $bas->getTimestamp() + 7200 < $simdi->getTimestamp()) continue;
        $ligler[(string) $m['lig']] = true;
        if ($lig !== '' && $m['lig'] !== $lig) continue;
        $m['_bitti'] = ($m['durum'] ?? '') === 'bitti';
        $m['_canli'] = ($m['durum'] ?? '') === 'canli' || (!$m['_bitti'] && ($m['durum'] ?? '') !== 'ertelendi' && $bas->getTimestamp() <= $simdi->getTimestamp() && $bas->getTimestamp() + 7200 >= $simdi->getTimestamp());
        $gunler[$m['t']][] = $m;
    }
    ksort($gunler);
    $e = fn($s) => htmlspecialchars((string) $s, ENT_QUOTES, 'UTF-8');
    $h = '<section class="maclar">';
    $h .= '<h1>Maç Saatleri ve Yayın Kanalları</h1>';
    $h .= '<p class="maclar-giris">Süper Lig, Avrupa\'nın büyük ligleri ve UEFA kupalarında bugünün ve önümüzdeki günlerin maçları; Türkiye saatiyle başlama saati ve yayın kanalıyla.</p>';
    $h .= '<nav class="maclar-lig"><a href="?k=maclar"' . ($lig === '' ? ' class="secili"' : '') . '>Tümü</a>';
    foreach (array_keys($ligler) as $l) {
        $h .= '<a href="?k=maclar&amp;lig=' . rawurlencode($l) . '"' . ($l === $lig ? ' class="secili"' : '') . '>' . $e($l) . '</a>';
    }
    $h .= '</nav>';
    $hl = maclar_haftalar();
    $gecen = $hl ? '<a class="maclar-gecen" href="?k=maclar&amp;h=' . $e($hl[0]) . '">Geçmiş haftaların maç sonuçları →</a>' : '';
    if (!$gunler) $h .= '<h2 class="maclar-gun"><span>Önümüzdeki günler için listelenmiş maç yok.</span>' . $gecen . '</h2>';
    $ilk = true;
    foreach ($gunler as $t => $ms) {
        usort($ms, fn($a, $b) => [$a['s'], $a['lig']] <=> [$b['s'], $b['lig']]);
        $h .= '<h2 class="maclar-gun"><span>' . maclar_gun($t) . '</span>' . ($ilk ? $gecen : '') . '</h2>';
        $ilk = false;
        $h .= '<table class="maclar-tablo"><thead><tr><th>Saat</th><th>Maç</th><th>Lig</th><th>Kanal</th></tr></thead><tbody>';
        foreach ($ms as $m) {
            $kanal = trim((string) ($m['kanal'] ?? '')) !== '' ? $e($m['kanal']) : '<span class="soluk">Açıklanmadı</span>';
            $skor = trim((string) ($m['skor'] ?? ''));
            $ortasi = $skor !== '' ? ' <span class="skor">' . $e(str_replace('-', ' – ', $skor)) . '</span> ' : ' – ';
            $etiket = ($m['durum'] ?? '') === 'ertelendi' ? ' <b class="ms">ERT.</b>' : ($m['_bitti'] ? ' <b class="ms">MS</b>' : ($m['_canli'] ? ' <b>CANLI' . (trim((string) ($m['dk'] ?? '')) !== '' ? ' ' . $e($m['dk']) : '') . '</b>' : ''));
            $sinif = $m['_canli'] ? ' class="mac-canli"' : ($m['_bitti'] ? ' class="mac-bitti"' : '');
            $h .= '<tr' . $sinif . '><td class="saat">' . $e($m['s']) . $etiket
                . '</td><td class="mac">' . $e($m['ev']) . $ortasi . $e($m['dep']) . '</td><td class="lig">' . $e($m['lig']) . '</td><td class="kanal">' . $kanal . '</td></tr>';
        }
        $h .= '</tbody></table>';
    }
    if (!empty($j['guncelleme'])) $h .= '<p class="soluk">Son güncelleme: ' . $e(substr((string) $j['guncelleme'], 0, 16)) . '. Saatler ve kanallar yayıncıların programlarına göre değişebilir.</p>';
    if ($hl) {
        $h .= '<div class="maclar-arsiv"><h2>Geçmiş haftaların maç sonuçları</h2><nav>';
        foreach ($hl as $hf) $h .= '<a href="?k=maclar&amp;h=' . $e($hf) . '">' . $e(maclar_hafta_ad($hf)) . '</a>';
        $h .= '</nav></div>';
    }
    $h .= '<div class="maclar-seo">' . strip_tags((string) ($j['seo'] ?? ''), '<p><h2><h3><ul><ol><li><strong><b><em><i><a><br>') . '</div>';
    $sss = is_array($j['sss'] ?? null) ? $j['sss'] : [];
    if ($sss) {
        $h .= '<div class="maclar-sss"><h2>Sık sorulan sorular</h2>';
        $ld = [];
        foreach ($sss as $s) {
            if (!is_array($s) || count($s) < 2) continue;
            $h .= '<h3>' . $e($s[0]) . '</h3><p>' . $e($s[1]) . '</p>';
            $ld[] = ['@type' => 'Question', 'name' => (string) $s[0], 'acceptedAnswer' => ['@type' => 'Answer', 'text' => (string) $s[1]]];
        }
        $h .= '</div><script type="application/ld+json">' . json_encode(['@context' => 'https://schema.org', '@type' => 'FAQPage', 'mainEntity' => $ld], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG) . '</script>';
    }
    return $h . '</section>';
}

const MACLAR_CSS = '.maclar-arsiv a.maclar-guncel{background:var(--kart);border-color:var(--vurgu);color:var(--vurgu);font-weight:700}.maclar-arsiv a.maclar-guncel:hover{background:var(--vurgu);color:#fff}.maclar-arsiv-ust{margin:10px 0 18px}.maclar-arsiv-ust h2{font-size:14px;text-transform:uppercase;letter-spacing:.4px;color:var(--soluk);margin:0 0 8px}.maclar-gun{display:flex;align-items:baseline;gap:6px 18px;flex-wrap:wrap}.maclar-gecen{font-size:14px;font-weight:600;color:var(--vurgu);white-space:nowrap;padding:3px 10px;border:1px solid var(--vurgu);border-radius:999px}.maclar-gecen:hover{text-decoration:underline}.maclar-arsiv{margin-top:28px}.maclar-arsiv h2{font-size:18px;margin:0 0 10px}.maclar-arsiv nav{display:flex;flex-wrap:wrap;gap:6px}.maclar-arsiv a{padding:5px 11px;border:1px solid var(--cizgi);border-radius:8px;font-size:13px;background:var(--kart)}.maclar-arsiv a.secili{background:var(--vurgu);border-color:var(--vurgu);color:#fff}.maclar-sayfa{display:flex;justify-content:space-between;gap:10px;margin:18px 0}.maclar-sayfa a{font-weight:600}.maclar-geri{margin:0 0 6px;font-size:14px}.maclar h1{margin:0 0 6px}.maclar-giris{color:var(--soluk);margin:0 0 10px}.maclar-lig{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0 18px}.maclar-lig a{padding:5px 11px;border:1px solid var(--cizgi);border-radius:999px;font-size:13px;background:var(--kart)}.maclar-lig a.secili{background:var(--vurgu);border-color:var(--vurgu);color:#fff}.maclar-gun{margin:22px 0 8px;font-size:18px}.maclar-tablo{width:100%;border-collapse:collapse;background:var(--kart);border:1px solid var(--cizgi);border-radius:10px;overflow:hidden}.maclar-tablo th{text-align:left;font-weight:600;font-size:12px;text-transform:uppercase;letter-spacing:.4px;color:var(--soluk);padding:8px 10px;border-bottom:1px solid var(--cizgi)}.maclar-tablo td{padding:10px;border-bottom:1px solid var(--cizgi);vertical-align:top;font-size:15px}.maclar-tablo tr:last-child td{border-bottom:0}.maclar-tablo .saat{white-space:nowrap;font-variant-numeric:tabular-nums;font-weight:700;width:70px}.maclar-tablo .mac{font-weight:600}.maclar-tablo .lig{color:var(--soluk);font-size:13px}.maclar-tablo .kanal{white-space:nowrap}.maclar-tablo tr.mac-canli .saat b{color:var(--vurgu);font-size:11px;margin-left:4px}.maclar-tablo .skor{display:inline-block;min-width:44px;text-align:center;font-weight:800;font-variant-numeric:tabular-nums;background:var(--cizgi);border-radius:6px;padding:0 6px;margin:0 4px}.maclar-tablo tr.mac-canli .skor{background:var(--vurgu);color:#fff}.maclar-tablo .saat b.ms{color:var(--soluk);font-size:11px;margin-left:4px}.maclar-tablo tr.mac-bitti{opacity:.85}.maclar .soluk{color:var(--soluk);font-size:13px}.maclar-seo,.maclar-sss{margin-top:32px;line-height:1.65;max-width:760px}@media(max-width:640px){.maclar-tablo thead{display:none}.maclar-tablo tr{display:grid;grid-template-columns:60px 1fr;border-bottom:1px solid var(--cizgi);padding:6px 0}.maclar-tablo td{border:0;padding:2px 8px}.maclar-tablo .saat{grid-row:span 3;white-space:normal;width:auto;line-height:1.3}.maclar-tablo tr.mac-canli .saat b,.maclar-tablo .saat b.ms{display:block;margin:3px 0 0;font-size:10px;letter-spacing:.3px}.maclar-tablo .kanal{white-space:normal;font-size:14px}}';

maclar_esitle();
