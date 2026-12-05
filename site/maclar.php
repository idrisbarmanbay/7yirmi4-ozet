<?php
declare(strict_types=1);

/* Maç Saatleri: GitHub deposundaki (OZET_DEPO) maclar/program.json dosyasından çekilir, sunucuda maclar/program.json olarak saklanır.
 * program.json: {"guncelleme": "...", "maclar": [{"t":"YYYY-AA-GG","s":"SS:DD","lig":"…","ev":"…","dep":"…","kanal":"…"}], "seo": "<h2>…", "sss": [["soru","cevap"]]}
 * Site en çok OZET_ESITLE_SN saniyede bir yeni sürüme bakar. Oynanmış maçlar (başlama + 2 saat) listeden düşer. */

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
        if (!$bas || $bas->getTimestamp() + 7200 < $simdi->getTimestamp()) continue;
        $ligler[(string) $m['lig']] = true;
        if ($lig !== '' && $m['lig'] !== $lig) continue;
        $m['_canli'] = $bas->getTimestamp() <= $simdi->getTimestamp();
        $gunler[$m['t']][] = $m;
    }
    ksort($gunler);
    $e = fn($s) => htmlspecialchars((string) $s, ENT_QUOTES, 'UTF-8');
    $h = '<section class="maclar">';
    $h .= '<h1>Maç Saatleri ve Yayın Kanalları</h1>';
    $h .= '<p class="maclar-giris">Süper Lig, Avrupa\'nın büyük ligleri ve UEFA kupalarında bugünün ve önümüzdeki günlerin maçları; Türkiye saatiyle başlama saati ve yayın kanalıyla.</p>';
    $h .= '<nav class="maclar-lig"><a href="?s=maclar"' . ($lig === '' ? ' class="secili"' : '') . '>Tümü</a>';
    foreach (array_keys($ligler) as $l) {
        $h .= '<a href="?s=maclar&amp;lig=' . rawurlencode($l) . '"' . ($l === $lig ? ' class="secili"' : '') . '>' . $e($l) . '</a>';
    }
    $h .= '</nav>';
    if (!$gunler) $h .= '<p>Önümüzdeki günler için listelenmiş maç yok.</p>';
    foreach ($gunler as $t => $ms) {
        usort($ms, fn($a, $b) => [$a['s'], $a['lig']] <=> [$b['s'], $b['lig']]);
        $h .= '<h2 class="maclar-gun">' . maclar_gun($t) . '</h2><table class="maclar-tablo"><thead><tr><th>Saat</th><th>Maç</th><th>Lig</th><th>Kanal</th></tr></thead><tbody>';
        foreach ($ms as $m) {
            $kanal = trim((string) ($m['kanal'] ?? '')) !== '' ? $e($m['kanal']) : '<span class="soluk">Açıklanmadı</span>';
            $h .= '<tr' . ($m['_canli'] ? ' class="canli"' : '') . '><td class="saat">' . $e($m['s']) . ($m['_canli'] ? ' <b>CANLI</b>' : '')
                . '</td><td class="mac">' . $e($m['ev']) . ' – ' . $e($m['dep']) . '</td><td class="lig">' . $e($m['lig']) . '</td><td class="kanal">' . $kanal . '</td></tr>';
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

const MACLAR_CSS = '.maclar-lig{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0 18px}.maclar-lig a{padding:5px 10px;border:1px solid rgba(127,127,127,.35);border-radius:999px;font-size:.85em;text-decoration:none;color:inherit}.maclar-lig a.secili{background:#c8102e;color:#fff;border-color:#c8102e}.maclar-gun{margin:22px 0 8px;font-size:1.1em}.maclar-tablo{width:100%;border-collapse:collapse;font-size:.95em}.maclar-tablo th{text-align:left;font-weight:600;font-size:.8em;opacity:.65;padding:6px 8px;border-bottom:1px solid rgba(127,127,127,.3)}.maclar-tablo td{padding:9px 8px;border-bottom:1px solid rgba(127,127,127,.15);vertical-align:top}.maclar-tablo .saat{white-space:nowrap;font-variant-numeric:tabular-nums;font-weight:600;width:64px}.maclar-tablo .mac{font-weight:600}.maclar-tablo .lig{opacity:.7;font-size:.88em}.maclar-tablo .kanal{white-space:nowrap}.maclar-tablo tr.canli .saat b{color:#c8102e;font-size:.7em;margin-left:4px}.maclar .soluk{opacity:.55}.maclar-seo,.maclar-sss{margin-top:32px;line-height:1.6}@media(max-width:640px){.maclar-tablo thead{display:none}.maclar-tablo tr{display:grid;grid-template-columns:56px 1fr;padding:8px 0;border-bottom:1px solid rgba(127,127,127,.15)}.maclar-tablo td{border:0;padding:2px 6px}.maclar-tablo .saat{grid-row:span 3}.maclar-tablo .kanal{white-space:normal;font-size:.88em}}';

maclar_esitle();
