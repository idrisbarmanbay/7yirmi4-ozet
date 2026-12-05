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
    } catch (Throwable $x) { depo_hata($x); }
}

function maclar_yukle(): array {
    $j = json_decode((string) @file_get_contents(maclar_dosyasi()), true);
    return is_array($j) ? $j : ['maclar' => [], 'seo' => '', 'sss' => []];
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
    $on = $fark === 0 ? 'Bugün · ' : ($fark === 1 ? 'Yarın · ' : '');
    return $on . (int) $d->format('j') . ' ' . $ay[(int) $d->format('n')] . ' ' . $gun[(int) $d->format('w')];
}

/** Maç Saatleri sayfasının gövdesi (HTML). $lig verilirse yalnızca o lig. */
function maclar_html(string $lig = ''): string {
    $j = maclar_yukle();
    $z = new DateTimeZone('Europe/Istanbul');
    $simdi = new DateTime('now', $z);
    $gunler = [];
    $ligler = [];
    foreach ($j['maclar'] as $m) {
        if (!is_array($m) || !preg_match('~^\d{4}-\d{2}-\d{2}$~', (string) ($m['t'] ?? '')) || !preg_match('~^\d{2}:\d{2}$~', (string) ($m['s'] ?? ''))) continue;
        $bas = DateTime::createFromFormat('Y-m-d H:i', $m['t'] . ' ' . $m['s'], $z);
        if (!$bas) continue;
        $skorlu = trim((string) ($m['skor'] ?? '')) !== '';
        // Skoru girilmiş maçlar gün bitene kadar listede kalır; diğerleri başlama + 2 saatte düşer.
        if ($skorlu ? $m['t'] < $simdi->format('Y-m-d') : $bas->getTimestamp() + 7200 < $simdi->getTimestamp()) continue;
        $ligler[(string) $m['lig']] = true;
        if ($lig !== '' && $m['lig'] !== $lig) continue;
        $m['_bitti'] = ($m['durum'] ?? '') === 'bitti';
        $m['_canli'] = ($m['durum'] ?? '') === 'canli' || (!$m['_bitti'] && $bas->getTimestamp() <= $simdi->getTimestamp() && $bas->getTimestamp() + 7200 >= $simdi->getTimestamp());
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
    if (!$gunler) $h .= '<p>Önümüzdeki günler için listelenmiş maç yok.</p>';
    foreach ($gunler as $t => $ms) {
        usort($ms, fn($a, $b) => [$a['s'], $a['lig']] <=> [$b['s'], $b['lig']]);
        $h .= '<h2 class="maclar-gun">' . maclar_gun($t) . '</h2><table class="maclar-tablo"><thead><tr><th>Saat</th><th>Maç</th><th>Lig</th><th>Kanal</th></tr></thead><tbody>';
        foreach ($ms as $m) {
            $kanal = trim((string) ($m['kanal'] ?? '')) !== '' ? $e($m['kanal']) : '<span class="soluk">Açıklanmadı</span>';
            $skor = trim((string) ($m['skor'] ?? ''));
            $ortasi = $skor !== '' ? ' <span class="skor">' . $e(str_replace('-', ' – ', $skor)) . '</span> ' : ' – ';
            $etiket = $m['_bitti'] ? ' <b class="ms">MS</b>' : ($m['_canli'] ? ' <b>CANLI' . (trim((string) ($m['dk'] ?? '')) !== '' ? ' ' . $e($m['dk']) : '') . '</b>' : '');
            $sinif = $m['_canli'] ? ' class="mac-canli"' : ($m['_bitti'] ? ' class="mac-bitti"' : '');
            $h .= '<tr' . $sinif . '><td class="saat">' . $e($m['s']) . $etiket
                . '</td><td class="mac">' . $e($m['ev']) . $ortasi . $e($m['dep']) . '</td><td class="lig">' . $e($m['lig']) . '</td><td class="kanal">' . $kanal . '</td></tr>';
        }
        $h .= '</tbody></table>';
    }
    if (!empty($j['guncelleme'])) $h .= '<p class="soluk">Son güncelleme: ' . $e(substr((string) $j['guncelleme'], 0, 16)) . '. Saatler ve kanallar yayıncıların programlarına göre değişebilir.</p>';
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

const MACLAR_CSS = '.maclar h1{margin:0 0 6px}.maclar-giris{color:var(--soluk);margin:0 0 10px}.maclar-lig{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0 18px}.maclar-lig a{padding:5px 11px;border:1px solid var(--cizgi);border-radius:999px;font-size:13px;background:var(--kart)}.maclar-lig a.secili{background:var(--vurgu);border-color:var(--vurgu);color:#fff}.maclar-gun{margin:22px 0 8px;font-size:18px}.maclar-tablo{width:100%;border-collapse:collapse;background:var(--kart);border:1px solid var(--cizgi);border-radius:10px;overflow:hidden}.maclar-tablo th{text-align:left;font-weight:600;font-size:12px;text-transform:uppercase;letter-spacing:.4px;color:var(--soluk);padding:8px 10px;border-bottom:1px solid var(--cizgi)}.maclar-tablo td{padding:10px;border-bottom:1px solid var(--cizgi);vertical-align:top;font-size:15px}.maclar-tablo tr:last-child td{border-bottom:0}.maclar-tablo .saat{white-space:nowrap;font-variant-numeric:tabular-nums;font-weight:700;width:70px}.maclar-tablo .mac{font-weight:600}.maclar-tablo .lig{color:var(--soluk);font-size:13px}.maclar-tablo .kanal{white-space:nowrap}.maclar-tablo tr.mac-canli .saat b{color:var(--vurgu);font-size:11px;margin-left:4px}.maclar-tablo .skor{display:inline-block;min-width:44px;text-align:center;font-weight:800;font-variant-numeric:tabular-nums;background:var(--cizgi);border-radius:6px;padding:0 6px;margin:0 4px}.maclar-tablo tr.mac-canli .skor{background:var(--vurgu);color:#fff}.maclar-tablo .saat b.ms{color:var(--soluk);font-size:11px;margin-left:4px}.maclar-tablo tr.mac-bitti{opacity:.85}.maclar .soluk{color:var(--soluk);font-size:13px}.maclar-seo,.maclar-sss{margin-top:32px;line-height:1.65;max-width:760px}@media(max-width:640px){.maclar-tablo thead{display:none}.maclar-tablo tr{display:grid;grid-template-columns:60px 1fr;border-bottom:1px solid var(--cizgi);padding:6px 0}.maclar-tablo td{border:0;padding:2px 8px}.maclar-tablo .saat{grid-row:span 3;white-space:normal;width:auto;line-height:1.3}.maclar-tablo tr.mac-canli .saat b,.maclar-tablo .saat b.ms{display:block;margin:3px 0 0;font-size:10px;letter-spacing:.3px}.maclar-tablo .kanal{white-space:normal;font-size:14px}}';

maclar_esitle();
