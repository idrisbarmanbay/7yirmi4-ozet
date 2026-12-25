# Manşet Tamamla verisi: son 14 günün Günün Özeti maddelerinden boşluk doldurma soruları üretir.
# Kullanım: python3 oyunlar/manset_yap.py  (depo kökünden) -> oyunlar/manset.json
import json, os, re, random, datetime
random.seed()
kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dosyalar = sorted(f for f in os.listdir(os.path.join(kok, "ozet")) if re.match(r"\d{4}-\d\d-\d\d-\d\d\.json$", f))
son = datetime.date.fromisoformat(dosyalar[-1][:10]); sinir = son - datetime.timedelta(days=14)
maddeler = []
for f in dosyalar:
    if datetime.date.fromisoformat(f[:10]) < sinir: continue
    d = json.load(open(os.path.join(kok, "ozet", f), encoding="utf-8"))
    for b in d.get("bolumler", []):
        for h in b.get("haberler", []):
            m = h.get("metin", "").strip()
            if 40 <= len(m) <= 230 and h.get("link"): maddeler.append({"m": m, "k": h.get("kaynak", ""), "l": h["link"], "t": f[:10], "b": b.get("baslik", "")})
BUYUK = "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ"
YASAK = {"Yeni", "Genel", "Başkanı", "Bakanı", "Bakan", "Türkiye", "Cumhurbaşkanı", "Başkan", "Milli", "Bakanlığı", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık", "AA", "Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"}
SOZ = set(open(os.path.join(kok, "oyunlar", "sozluk.txt"), encoding="utf-8").read().split("\n"))
kucuk = lambda w: w.replace("I", "ı").replace("İ", "i").lower()
def adaylar(m):
    out = []
    for i, tok in enumerate(re.finditer(r"[0-9][0-9.,]*|[A-ZÇĞİÖŞÜ][\wçğıöşüÇĞİÖŞÜ\-]+", m)):
        w = tok.group(0); base = w.split("'")[0].split("’")[0]
        if tok.start() == 0: continue
        if base[0].isdigit():
            if len(base.strip(".,")) >= 2: out.append(("n", base.strip(".,"), tok.start()))
        elif len(base) >= 4 and base not in YASAK and not base.isupper() and kucuk(base) not in SOZ: out.append(("a", base, tok.start()))
    return out
havuz_a = sorted({b for x in maddeler for t, b, _ in adaylar(x["m"]) if t == "a"})
havuz_b = {}
for x in maddeler:
    for t, b, _ in adaylar(x["m"]):
        if t == "a": havuz_b.setdefault(x["b"], set()).add(b)
def sayi_celdirici(s):
    temiz = s.replace(".", "").replace(",", ".")
    try: v = float(temiz)
    except: return None
    ondalik = "," in s
    if not ondalik and "." not in s and len(s) == 4 and 1900 <= v <= 2100:
        return [str(int(v) + d) for d in random.sample([-3, -2, -1, 1, 2], 3)]
    def fmt(x):
        if ondalik: return f"{x:.{len(s.split(',')[1])}f}".replace(".", ",")
        x = int(round(x)); return f"{x:,}".replace(",", ".") if "." in s else str(x)
    oranlar = random.sample([0.5, 0.75, 0.8, 1.25, 1.5, 2, 0.9, 1.1], 8)
    c = []
    for o in oranlar:
        y = fmt(v * o)
        if y != s and y not in c and y not in ("0", "0,0"): c.append(y)
        if len(c) == 3: break
    return c if len(c) == 3 else None
sorular = []
random.shuffle(maddeler)
for x in maddeler:
    ad = adaylar(x["m"])
    if not ad: continue
    ad.sort(key=lambda a: (a[0] != "a", -len(a[1]))); t, base, pos = random.choice(ad[:3])
    if t == "a":
        uy = lambda w: w != base and w.lower() not in x["m"].lower()
        ayni = [w for w in havuz_b.get(x["b"], ()) if uy(w)]
        diger = [w for w in havuz_a if uy(w) and w not in ayni]
        ayni.sort(key=lambda w: abs(len(w) - len(base))); ayni = ayni[:8]
        sec = random.sample(ayni, min(3, len(ayni)))
        if len(sec) < 3: sec += random.sample(diger, 3 - len(sec))
        y = sec
    else:
        y = sayi_celdirici(base)
        if not y: continue
    s = x["m"][:pos] + "___" + x["m"][pos + len(base):]
    sorular.append({"s": s, "d": base, "y": y, "k": x["k"], "l": x["l"], "t": x["t"], "b": x["b"]})
    if len(sorular) >= 40: break
json.dump({"guncelleme": str(son), "aralik": f"{sinir} – {son}", "sorular": sorular}, open(os.path.join(kok, "oyunlar", "manset.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(sorular), "soru")
