from ek import *

# ======================= SOLITAIRE =======================
govde = seviye("1 kart çek", "3 kart çek", "3 kart · 3 tur") + skor("Puan", "Hamle", "Süre", "Kazanılan") + '''  <style>
  .sl-kap{position:relative;width:100%;user-select:none;touch-action:manipulation}
  .kt{position:absolute;border-radius:7px;background:#fff;border:1px solid #bbb;color:#16181d;font-weight:800;box-shadow:0 1px 2px rgba(0,0,0,.25);cursor:pointer;overflow:hidden;transition:left .12s,top .12s}
  .kt.kirmizi{color:#d4121e}
  .kt .k1{position:absolute;left:4px;top:2px;line-height:1;text-align:center}
  .kt .k2{position:absolute;right:4px;bottom:2px;line-height:1}
  .kt.arka{background:repeating-linear-gradient(45deg,#c81a26 0 6px,#a8121d 6px 12px);border:2px solid #fff}
  .yuva{position:absolute;border-radius:7px;border:2px dashed rgba(255,255,255,.35);cursor:pointer;display:flex;align-items:center;justify-content:center;color:rgba(255,255,255,.45);font-size:22px}
  .sl-masa{background:#1f6b3a;border-radius:14px;padding:8px}
  .kt.sec{outline:3px solid #ffb703}
  .kt.salla{animation:salla .3s}
  @keyframes salla{25%{transform:translateX(-4px)}75%{transform:translateX(4px)}}
  .sl-alt{display:flex;gap:8px;justify-content:center;margin-top:10px;flex-wrap:wrap}
  .sl-alt button{padding:8px 14px;border:1px solid var(--cizgi);background:var(--kart);color:var(--yazi);border-radius:999px;font-weight:700;cursor:pointer}
  </style>
  <section class="kart" aria-live="polite">
    <div class="sl-masa"><div class="sl-kap" id="masa"></div></div>
    <div class="sl-alt"><button id="geri">↶ Geri al</button><button id="otomatik" hidden>⚡ Otomatik bitir</button><button id="yeniEl">Yeni el</button></div>
    <p style="text-align:center;font-size:13px;color:var(--soluk);margin:8px 0 0">Karta dokun: uygun yere kendiliğinden gider. Desteye dokunarak kart çek.</p>
''' + sonuc("Yeni el →") + '''  </section>'''
js = SEV_JS + r"""
const RN=["","A","2","3","4","5","6","7","8","9","10","J","Q","K"], SU=["♠","♥","♦","♣"], kir=s=>s===1||s===2;
let st, gecmis, bitti, sn, zam, ist=depo("ist")||{kaz:0};
function yeni(){ clearInterval(zam); const d=karistir([...Array(52)].map((_,i)=>({s:i%4,r:Math.floor(i/4)+1,up:false})));
  st={tab:[[],[],[],[],[],[],[]], f:[[],[],[],[]], stok:[], atik:[], puan:0, hamle:0, tur:0};
  for(let c=0;c<7;c++) for(let r=0;r<=c;r++){ const k=d.pop(); k.up=r===c; st.tab[c].push(k); } st.stok=d;
  gecmis=[]; bitti=false; sn=0; sonucGizle(); zam=setInterval(()=>{ if(!bitti&&st.hamle){ sn++; $("s3").textContent=sureYaz(sn); } },1000); ciz(); }
const kaydet=()=>{ gecmis.push(JSON.stringify(st)); if(gecmis.length>200) gecmis.shift(); };
const cek=()=>ayar.seviye==="kolay"?1:3;
function stokTik(){ if(bitti) return;
  if(st.stok.length){ kaydet(); for(let i=0;i<cek()&&st.stok.length;i++){ const k=st.stok.pop(); k.up=true; st.atik.push(k); } st.hamle++; }
  else if(st.atik.length){ if(ayar.seviye==="zor"&&st.tur>=2){ bildir("Tur hakkın bitti"); return; } kaydet(); st.stok=st.atik.reverse().map(k=>({...k,up:false})); st.atik=[]; st.tur++; st.puan=Math.max(0,st.puan-(ayar.seviye==="kolay"?0:20)); st.hamle++; }
  ciz(); }
const fUygun=(k,f)=>f.length?(f[f.length-1].s===k.s&&f[f.length-1].r===k.r-1):k.r===1;
const tUygun=(k,t)=>t.length?(t[t.length-1].up&&kir(t[t.length-1].s)!==kir(k.s)&&t[t.length-1].r===k.r+1):k.r===13;
function cevir(){ st.tab.forEach(t=>{ if(t.length&&!t[t.length-1].up){ t[t.length-1].up=true; st.puan+=5; } }); }
function tasi(kaynak,i){ // kaynak: ["a"] atık, ["t",c], ["f",n]
  let dizi = kaynak[0]==="a"?st.atik:kaynak[0]==="t"?st.tab[kaynak[1]]:st.f[kaynak[1]];
  const parca=dizi.slice(i), k=parca[0];
  if(parca.length===1&&kaynak[0]!=="f"){ for(let n=0;n<4;n++) if(fUygun(k,st.f[n])){ kaydet(); st.f[n].push(dizi.pop()); st.puan+=10; return bit(); } }
  const sira=[...Array(7).keys()].filter(c=>!(kaynak[0]==="t"&&kaynak[1]===c));
  const hedef=sira.find(c=>st.tab[c].length&&tUygun(k,st.tab[c])) ?? (k.r===13&&!(kaynak[0]==="t"&&i===0)?sira.find(c=>!st.tab[c].length):undefined);
  if(hedef!==undefined){ kaydet(); st.tab[hedef].push(...dizi.splice(i)); st.puan+=kaynak[0]==="a"?5:kaynak[0]==="f"?-15:0; st.puan=Math.max(0,st.puan); return bit(); }
  return false; }
function bit(){ st.hamle++; cevir(); ciz(); if(st.f.every(f=>f.length===13)){ bitti=true; ist.kaz++; depo("ist",ist); const bonus=Math.max(0,700-sn); st.puan+=bonus; ciz();
  sonucGoster("Kazandın! 🃏🏆", `${st.hamle} hamle · ${sureYaz(sn)} · ${st.puan} puan (süre bonusu +${bonus})`); } return true; }
function tikla(kaynak,i,el){ if(bitti) return; if(!tasi(kaynak,i)){ el.classList.remove("salla"); void el.offsetWidth; el.classList.add("salla"); } }
function otomatik(){ let d=true; const adim=()=>{ d=false; for(let c=0;c<7&&!d;c++){ const t=st.tab[c]; if(t.length){ const k=t[t.length-1]; for(let n=0;n<4;n++) if(fUygun(k,st.f[n])){ st.f[n].push(t.pop()); st.puan+=10; st.hamle++; d=true; break; } } }
    ciz(); if(d) setTimeout(adim,90); else bit(); }; kaydet(); adim(); }
function ciz(){
  const m=$("masa"), W=m.clientWidth, g=Math.max(4,W*.012), cw=(W-6*g)/7, ch=cw*1.42, fs=Math.max(11,cw*.28);
  const kart=(k,x,y,attr="")=>k.up?`<div class="kt${kir(k.s)?" kirmizi":""}" ${attr} style="left:${x}px;top:${y}px;width:${cw}px;height:${ch}px;font-size:${fs}px"><span class="k1">${RN[k.r]}<br>${SU[k.s]}</span><span class="k2" style="font-size:${fs*1.5}px">${SU[k.s]}</span></div>`
    :`<div class="kt arka" ${attr} style="left:${x}px;top:${y}px;width:${cw}px;height:${ch}px"></div>`;
  const X=c=>c*(cw+g); let h="";
  h+=`<div class="yuva" data-a="stok" style="left:0;top:0;width:${cw}px;height:${ch}px">${ayar.seviye==="zor"&&st.tur>=2?"✕":"↻"}</div>`;
  if(st.stok.length) h+=kart({up:false},0,0,'data-a="stok"');
  const gor=st.atik.slice(-cek()); gor.forEach((k,j)=>{ const son=j===gor.length-1; h+=kart(k,X(1)+j*cw*.28,0,son?`data-a="atik" data-i="${st.atik.length-1}"`:""); });
  for(let n=0;n<4;n++){ h+=`<div class="yuva" style="left:${X(3+n)}px;top:0;width:${cw}px;height:${ch}px">A</div>`; const f=st.f[n]; if(f.length) h+=kart(f[f.length-1],X(3+n),0,`data-a="f" data-c="${n}" data-i="${f.length-1}"`); }
  const y0=ch+g*2.5; let maxY=y0+ch;
  st.tab.forEach((t,c)=>{ h+=`<div class="yuva" style="left:${X(c)}px;top:${y0}px;width:${cw}px;height:${ch}px"></div>`; let y=y0;
    const kapali=t.filter(k=>!k.up).length, acik=t.length-kapali, dy=Math.min(ch*.3, acik>1?(Math.max(ch*3.2, innerHeight*.55)-kapali*ch*.12)/(acik-1):ch*.3);
    t.forEach((k,i)=>{ h+=kart(k,X(c),y,k.up?`data-a="t" data-c="${c}" data-i="${i}"`:""); y+= k.up?Math.max(ch*.2,dy):ch*.12; });
    maxY=Math.max(maxY,y+ch); });
  m.innerHTML=h; m.style.height=maxY+"px";
  m.querySelectorAll("[data-a]").forEach(el=>el.onclick=()=>{ const a=el.dataset.a; if(a==="stok") return stokTik();
    if(a==="atik") tikla(["a"],+el.dataset.i,el); if(a==="t") tikla(["t",+el.dataset.c],+el.dataset.i,el); if(a==="f") tikla(["f",+el.dataset.c],+el.dataset.i,el); });
  $("otomatik").hidden=bitti||!!st.stok.length||!!st.atik.length||st.tab.some(t=>t.some(k=>!k.up));
  $("s1").textContent=st.puan; $("s2").textContent=st.hamle; $("s3").textContent=sureYaz(sn); $("s4").textContent=ist.kaz;
}
$("geri").onclick=()=>{ if(!gecmis.length||bitti) return; st=JSON.parse(gecmis.pop()); ciz(); };
$("otomatik").onclick=otomatik; $("yeniEl").onclick=yeni; $("sonraki").onclick=yeni; addEventListener("resize",ciz);
document.addEventListener("keydown",e=>{ if(P.acik()) return; if(e.key===" "){ e.preventDefault(); stokTik(); } if((e.ctrlKey||e.metaKey)&&e.key==="z") $("geri").click(); if(e.key==="Enter"&&bitti) yeni(); });
$("paylasAc").onclick=()=>P.ac({baslik:["SOLITAIRE"], alt:SEVAD[ayar.seviye]+" seviye", kutular:[[st.puan,"Puan"],[st.hamle,"Hamle"],[sureYaz(sn),"Süre"]], davet:"Sen daha hızlı bitirebilir misin?",
  metin:`7yirmi4 Solitaire 🃏 ${bitti?"Kazandım":"Oynuyorum"}: ${st.hamle} hamle, ${sureYaz(sn)}\nSen de dene 👉 ${SITE}`});
seviyeKur(yeni); yeni();
"""
seo = '''  <h2>Solitaire (Klondike) oyna</h2>
  <p>Windows'la birlikte dünyanın en çok oynanan kart oyunu hâline gelen <strong>Solitaire</strong> (Klondike, Türkiye'de "iskambil sabır oyunu" ya da "kağıt oyunu" diye de bilinir) şimdi tarayıcında. Amaç, 52 kartın hepsini as'tan papaza kadar türüne göre dört yuvaya dizmek. İndirme yok, üyelik yok, reklam yok.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Masadaki yedi sütunda kartları azalan sırada ve renkleri değişerek diz (kırmızı 7'nin üstüne siyah 6 gibi).</li><li>Bir karta dokununca kart, gidebileceği en uygun yere (önce sağ üstteki yuvalara, sonra sütunlara) kendiliğinden gider. Açık bir kartın altındaki diziyi de birlikte taşıyabilirsin.</li><li>Boş sütuna yalnızca papaz (K) ya da papazla başlayan dizi konabilir.</li><li>Sol üstteki desteye dokunarak kart çek. Deste bitince atık kartlar yeniden desteye döner.</li><li>Dört yuvanın hepsi papaza kadar dolunca kazanırsın. Tüm kartlar açıldığında "Otomatik bitir" düğmesi çıkar.</li></ol>
  <h2>Seviyeler</h2>
  <ul><li><strong>Kolay:</strong> Desteden tek tek kart çekilir, sınırsız tur.</li><li><strong>Orta:</strong> Desteden üçer kart çekilir (klasik Windows kuralı).</li><li><strong>Zor:</strong> Üçer kart, desteyi en fazla üç kez dolaşabilirsin.</li></ul>
  <h2>Puanlama</h2>
  <p>Yuvaya giden her kart 10, atıktan sütuna giden kart 5, açılan her kapalı kart 5 puan kazandırır. Yuvadan geri alınan kart 15 puan düşürür. Oyunu bitirince kalan süreye göre bonus eklenir. Hatalı hamleleri "Geri al" ile geri alabilirsin.</p>
  <h2>Solitaire taktikleri</h2>
  <ul><li>Önce kapalı kartı en çok olan sütunları açmaya çalış.</li><li>Elinde yerleştirecek papaz yoksa sütunu boşaltmak için acele etme.</li><li>Asları ve ikileri hemen yuvaya gönder, ama orta değerdeki kartları sütunlarda tutmak bazen işine yarar.</li></ul>'''
sss = [("Solitaire ücretsiz mi?", "Evet. Ücretsiz, sınırsız ve reklamsızdır; uygulama indirmen gerekmez."), ("Her el çözülebilir mi?", "Klondike'ta ellerin büyük çoğunluğu çözülebilir ama hepsi değil. Takılırsan Geri al ya da Yeni el düğmesini kullanabilirsin."),
       ("Telefonda nasıl oynanır?", "Taşımak istediğin karta dokunman yeterli; kart uygun yere kendiliğinden gider.")]
yaz("solitaire", sayfa("solitaire", "Solitaire", "Solitaire Oyna – Klondike İskambil Kart Oyunu Ücretsiz | 7yirmi4",
    "Klasik Solitaire (Klondike) oyna: kartları as'tan papaza diz. 1 ya da 3 kart çekme, geri alma, otomatik bitirme. Telefonda dokunarak oyna, ücretsiz.",
    "solitaire, solitaire oyna, klondike, iskambil oyunu, kart oyunu, sabır oyunu, windows solitaire, ücretsiz kart oyunları",
    "Solitaire", "Kartları as'tan papaza dört yuvaya diz.", govde, seo, sss, js, "Kart oyunu"))

# ======================= MAHJONG =======================
govde = seviye("44 taş", "78 taş", "106 taş") + skor("Kalan taş", "Süre", "En iyi süre", "Çözülen") + '''  <style>
  .mj-kap{position:relative;margin:0 auto;user-select:none;touch-action:manipulation}
  .mj-masa{background:radial-gradient(#2a6b4a,#173d2b);border-radius:14px;padding:10px 6px;overflow:hidden}
  .ts{position:absolute;border-radius:6px;background:linear-gradient(#fffdf6,#efe6cf);border:1px solid #b9ac8a;box-shadow:3px 4px 0 #a8956a,4px 5px 3px rgba(0,0,0,.35);display:flex;align-items:center;justify-content:center;cursor:pointer;line-height:1}
  .ts.kilit{filter:brightness(.72)}
  .ts.sec{background:linear-gradient(#fff3b0,#ffd966);border-color:#d49b00}
  .ts.ipucu{animation:ip .5s 3}
  @keyframes ip{50%{background:#9fe0ff}}
  .mj-alt{display:flex;gap:8px;justify-content:center;margin-top:10px;flex-wrap:wrap}
  .mj-alt button{padding:8px 14px;border:1px solid var(--cizgi);background:var(--kart);color:var(--yazi);border-radius:999px;font-weight:700;cursor:pointer}
  </style>
  <section class="kart" aria-live="polite">
    <div class="mj-masa"><div class="mj-kap" id="masa"></div></div>
    <div class="mj-alt"><button id="ipucu">💡 İpucu</button><button id="karistirB">🔀 Karıştır</button><button id="geri">↶ Geri al</button></div>
    <p style="text-align:center;font-size:13px;color:var(--soluk);margin:8px 0 0" id="durum">Aynı resimli iki serbest taşı seç. Serbest taş: üstü kapalı değil, sağı ya da solu boş.</p>
''' + sonuc("Yeni oyun →") + '''  </section>'''
js = SEV_JS + r"""
const SEM=["🍎","🍌","🍇","🍒","🍓","🍑","🍍","🥝","🍋","🍉","🥥","🌽","🥕","🍄","🌸","🌻","🌵","🍀","⭐","🌙","☀️","⚡","❄️","🔥","🐶","🐱","🐼","🦊","🐸","🐵","🦁","🐯","🐧","🐢","🐙","🦋"];
const DUZ={kolay:[[8,4],[6,2]], orta:[[10,5],[8,3],[4,1]], zor:[[10,6],[8,4],[6,2],[2,1]]};
let taslar, secili, gecmis, sn, zam, bitti, W0, H0, ist=depo("ist")||{enIyi:{},coz:0};
function konumlar(){ const d=DUZ[ayar.seviye], [w0,h0]=d[0], P=[]; W0=w0; H0=h0;
  d.forEach(([w,h],z)=>{ const ox=w0-w, oy=h0-h; for(let y=0;y<h;y++) for(let x=0;x<w;x++) P.push({x:ox+x*2,y:oy+y*2,z}); }); return P; }
const ust=(t,L)=>L.some(o=>o!==t&&o.z===t.z+1&&Math.abs(o.x-t.x)<2&&Math.abs(o.y-t.y)<2);
const yan=(t,L,s)=>L.some(o=>o!==t&&o.z===t.z&&o.x===t.x+2*s&&Math.abs(o.y-t.y)<2);
const serbest=(t,L)=>!ust(t,L)&&(!yan(t,L,-1)||!yan(t,L,1));
function dagit(L,semboller){ // çözülebilir dağıtım: rastgele serbest çiftleri sırayla çıkar
  for(let dene=0;dene<200;dene++){ let kalan=L.slice(), ciftler=[], ok=true;
    while(kalan.length){ const f=kalan.filter(t=>serbest(t,kalan)); if(f.length<2){ ok=false; break; }
      const a=f[Math.floor(Math.random()*f.length)]; let b; do{ b=f[Math.floor(Math.random()*f.length)]; }while(b===a); ciftler.push([a,b]); kalan=kalan.filter(t=>t!==a&&t!==b); }
    if(ok){ const s=karistir(semboller); ciftler.forEach(([a,b],i)=>{ a.k=s[i]; b.k=s[i]; }); return true; } }
  return false; }
function yeni(){ clearInterval(zam); taslar=konumlar(); const n=taslar.length/2, s=karistir(SEM); dagit(taslar,[...Array(n)].map((_,i)=>s[i%s.length]));
  secili=null; gecmis=[]; sn=0; bitti=false; sonucGizle(); zam=setInterval(()=>{ if(!bitti){ sn++; $("s2").textContent=sureYaz(sn); } },1000); ciz(); }
function hamleVar(){ const f=taslar.filter(t=>serbest(t,taslar)); for(let i=0;i<f.length;i++) for(let j=i+1;j<f.length;j++) if(f[i].k===f[j].k) return [f[i],f[j]]; return null; }
function ciz(){
  const m=$("masa"), Wk=m.parentElement.clientWidth-12, tw=Math.min(52,(Wk-10)/(W0+.4)), th=tw*1.3, d=Math.max(2,tw*.09);
  m.style.width=(W0*tw+10)+"px"; m.style.height=(H0*th+12)+"px";
  const sirali=taslar.slice().sort((a,b)=>a.z-b.z||a.y-b.y||b.x-a.x);
  m.innerHTML=sirali.map(t=>{ const i=taslar.indexOf(t), sb=serbest(t,taslar);
    return `<div class="ts${t===secili?" sec":""}${!sb&&ayar.seviye==="kolay"?" kilit":""}" data-i="${i}" style="left:${t.x*tw/2-t.z*d+6}px;top:${t.y*th/2-t.z*d+8}px;width:${tw-2}px;height:${th-2}px;font-size:${tw*.62}px;z-index:${t.z*100+t.y*2}">${t.k}</div>`; }).join("");
  m.querySelectorAll(".ts").forEach(el=>el.onclick=()=>sec(taslar[+el.dataset.i],el));
  $("s1").textContent=taslar.length; $("s2").textContent=sureYaz(sn); $("s3").textContent=ist.enIyi[ayar.seviye]?sureYaz(ist.enIyi[ayar.seviye]):"–"; $("s4").textContent=ist.coz;
}
function sec(t,el){ if(bitti) return; if(!serbest(t,taslar)){ bildir("Bu taş serbest değil"); return; }
  if(secili===t){ secili=null; ciz(); return; }
  if(secili&&secili.k===t.k){ gecmis.push([secili,t]); taslar=taslar.filter(x=>x!==t&&x!==secili); secili=null; ciz(); kontrol(); return; }
  secili=t; ciz(); }
function kontrol(){ if(!taslar.length){ bitti=true; ist.coz++; const e=ist.enIyi[ayar.seviye]; if(!e||sn<e) ist.enIyi[ayar.seviye]=sn; depo("ist",ist); ciz();
    sonucGoster("Tebrikler! 🀄", `Tüm taşları ${sureYaz(sn)} sürede temizledin.`); return; }
  if(!hamleVar()){ $("durum").textContent="Hamle kalmadı; taşlar karıştırılıyor…"; setTimeout(()=>{ karistirTas(); $("durum").textContent="Taşlar karıştırıldı. Aynı resimli iki serbest taşı seç."; },900); } }
function karistirTas(){ const sm=taslar.map(t=>t.k).sort(), ciftS=[]; for(let i=0;i<sm.length;i+=2) ciftS.push(sm[i]); if(!dagit(taslar,ciftS)) taslar.forEach((t,i)=>t.k=sm[i]); secili=null; ciz(); }
$("ipucu").onclick=()=>{ const h=hamleVar(); if(!h) return; ciz(); h.forEach(t=>{ const el=$("masa").querySelector(`[data-i="${taslar.indexOf(t)}"]`); el.classList.add("ipucu"); }); sn+=10; };
$("karistirB").onclick=()=>{ if(!bitti){ karistirTas(); sn+=20; } };
$("geri").onclick=()=>{ if(!gecmis.length||bitti) return; taslar.push(...gecmis.pop()); secili=null; ciz(); };
$("sonraki").onclick=yeni; addEventListener("resize",ciz);
document.addEventListener("keydown",e=>{ if(!P.acik()&&e.key==="Enter"&&bitti) yeni(); });
$("paylasAc").onclick=()=>P.ac({baslik:["MAHJONG"], alt:SEVAD[ayar.seviye]+" seviye", kutular:[[taslar.length,"Kalan taş"],[sureYaz(sn),"Süre"],[ist.coz,"Çözülen"]], davet:"Sen daha hızlı bitirebilir misin?",
  metin:`7yirmi4 Mahjong 🀄 ${bitti?"Bitirdim":"Oynuyorum"}: ${sureYaz(sn)}\nSen de dene 👉 ${SITE}`});
seviyeKur(yeni); yeni();
"""
seo = '''  <h2>Mahjong solitaire oyna</h2>
  <p><strong>Mahjong</strong> (mahjong solitaire, mahjong eşleştirme) dünyanın en çok oynanan tarayıcı oyunları arasında. Katmanlar hâlinde dizilmiş taşlardan aynı resme sahip iki serbest taşı eşleştirerek masayı temizlersin. Klasik Çin taşları yerine meyve, hayvan ve doğa simgeleri kullanılır; böylece taşlar telefonda bile kolayca seçilir.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Aynı simgeye sahip iki <strong>serbest</strong> taşa dokun; ikisi birden kaybolur.</li><li>Serbest taş: üstünde başka taş olmayan ve sağı ya da solundan en az biri boş olan taştır.</li><li>Tüm taşları kaldırınca oyunu kazanırsın.</li><li>Hamle kalmazsa kalan taşlar kendiliğinden karıştırılır. İpucu (+10 sn) ve Karıştır (+20 sn) düğmeleri süre cezası ekler; "Geri al" son eşleşmeyi geri getirir.</li></ol>
  <h2>Seviyeler</h2>
  <ul><li><strong>Kolay:</strong> 2 katlı, 44 taş. Seçilemeyen taşlar koyu görünür.</li><li><strong>Orta:</strong> 3 katlı, 78 taş.</li><li><strong>Zor:</strong> 4 katlı, 106 taş; serbest taşlar işaretlenmez.</li></ul>
  <p>Her dağıtım çözülebilir şekilde oluşturulur: doğru sırayla oynarsan masanın tamamını temizlemek her zaman mümkündür.</p>
  <h2>Mahjong taktikleri</h2>
  <ul><li>Önce üst katlardaki ve uzun sıraların uçlarındaki taşları aç.</li><li>Bir simgenin dört taşı da görünüyorsa hangi ikisini eşleştireceğini düşün: altında taş kapatanı seç.</li><li>Kolay görünen eşleşmeleri hemen yapmak yerine, bloke edici taşları kaldıran hamlelere öncelik ver.</li></ul>'''
sss = [("Mahjong ücretsiz mi?", "Evet, ücretsiz, sınırsız ve reklamsızdır."), ("Her oyun çözülebilir mi?", "Evet. Taşlar, çözülebilir bir sıra garanti edilerek dağıtılır. Hamle kalmazsa kalan taşlar yeniden çözülebilir şekilde karıştırılır."),
       ("Hangi taşları seçebilirim?", "Üstü kapalı olmayan ve sağı ya da solu boş olan taşları seçebilirsin.")]
yaz("mahjong", sayfa("mahjong", "Mahjong", "Mahjong Oyna – Mahjong Solitaire Eşleştirme Oyunu Ücretsiz | 7yirmi4",
    "Mahjong solitaire oyna: aynı resimli serbest taşları eşleştir, masayı temizle. 3 seviye, çözülebilir dağıtım, ipucu ve karıştırma. Telefonda ücretsiz.",
    "mahjong, mahjong oyna, mahjong solitaire, mahjong oyunu, taş eşleştirme, eşleştirme oyunu, mahjong connect, ücretsiz mahjong",
    "Mahjong", "Aynı resimli iki serbest taşı eşleştir, masayı temizle.", govde, seo, sss, js, "Bulmaca"))

# ======================= DAMA =======================
govde = seviye("Acemi rakip", "Usta rakip", "Uzman rakip") + '''  <div class="kategoriler" id="mod"><button data-m="pc">Bilgisayara karşı</button><button data-m="iki">İki kişilik</button></div>
''' + skor("Beyaz taş", "Siyah taş", "Kazanılan", "Oynanan") + '''  <style>
  .dm{display:grid;grid-template-columns:repeat(8,1fr);width:min(100%,480px);margin:0 auto;border:6px solid #6b3f1d;border-radius:8px;user-select:none}
  .dm button{aspect-ratio:1;border:0;padding:0;display:flex;align-items:center;justify-content:center;cursor:pointer;position:relative}
  .dm button.a{background:#f0d9b5} .dm button.k{background:#d6b07f}
  .dm button.son{box-shadow:inset 0 0 0 3px rgba(255,183,3,.75)}
  .dm button.hedef::after{content:"";width:30%;height:30%;border-radius:50%;background:rgba(31,138,76,.7)}
  .dm button.zorunlu{box-shadow:inset 0 0 0 3px #d4121e}
  .tas{width:78%;height:78%;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:clamp(14px,4.5vw,24px);box-shadow:0 3px 0 rgba(0,0,0,.35);pointer-events:none}
  .tas.b{background:radial-gradient(circle at 35% 30%,#fff,#ddd);border:2px solid #aaa;color:#b8860b}
  .tas.s{background:radial-gradient(circle at 35% 30%,#555,#111);border:2px solid #000;color:#ffd24a}
  .dm button.secili .tas{outline:3px solid #1f8a4c;outline-offset:2px}
  .dm-sira{text-align:center;font-weight:800;margin:0 0 10px}
  </style>
  <section class="kart" aria-live="polite">
    <p class="dm-sira" id="sira"></p>
    <div class="dm" id="dm"></div>
''' + sonuc("Yeni oyun →") + '''  </section>'''
js = SEV_JS + r"""
// Türk daması: 1 beyaz taş, 2 beyaz dama, -1 siyah taş, -2 siyah dama. Beyaz aşağıda, yukarı ilerler.
const YON4=[[-1,0],[1,0],[0,-1],[0,1]];
let mod=depo("mod")||"pc", b, sira, secili, hamleler, son=[], bitti, sessiz, ist=depo("ist")||{kaz:0,oyn:0};
const ic=(r,c)=>r>=0&&c>=0&&r<8&&c<8, renk=v=>Math.sign(v);
function bas(){ const t=Array(64).fill(0); for(let c=0;c<8;c++){ t[8+c]=-1; t[16+c]=-1; t[40+c]=1; t[48+c]=1; } return t; }
function yonler(v){ if(Math.abs(v)===2) return YON4; return v>0?[[-1,0],[0,-1],[0,1]]:[[1,0],[0,-1],[0,1]]; }
function yakala(t,r,c,v,son,yol,alinan,out){ // çoklu alma
  let devam=false;
  for(const [dr,dc] of yonler(v)){ if(son&&dr===-son[0]&&dc===-son[1]) continue;
    if(Math.abs(v)===2){ let rr=r+dr, cc=c+dc; while(ic(rr,cc)&&t[rr*8+cc]===0){ rr+=dr; cc+=dc; }
      if(!ic(rr,cc)||renk(t[rr*8+cc])!==-renk(v)) continue; const er=rr, ec=cc; rr+=dr; cc+=dc;
      while(ic(rr,cc)&&t[rr*8+cc]===0){ const t2=t.slice(); t2[r*8+c]=0; t2[er*8+ec]=0; t2[rr*8+cc]=v; devam=true; yakala(t2,rr,cc,v,[dr,dc],[...yol,[rr,cc]],[...alinan,[er,ec]],out); rr+=dr; cc+=dc; } }
    else { const er=r+dr, ec=c+dc, rr=r+2*dr, cc=c+2*dc; if(!ic(rr,cc)||renk(t[er*8+ec])!==-renk(v)||t[rr*8+cc]!==0) continue;
      const t2=t.slice(); t2[r*8+c]=0; t2[er*8+ec]=0; t2[rr*8+cc]=v; devam=true; yakala(t2,rr,cc,v,[dr,dc],[...yol,[rr,cc]],[...alinan,[er,ec]],out); } }
  if(!devam&&alinan.length) out.push({yol,alinan}); }
function tumHamle(t,oyuncu){ const al=[], nor=[];
  for(let i=0;i<64;i++){ const v=t[i]; if(renk(v)!==oyuncu) continue; const r=Math.floor(i/8), c=i%8; const o=[]; yakala(t,r,c,v,null,[[r,c]],[],o); al.push(...o);
    if(!al.length) for(const [dr,dc] of yonler(v)){ let rr=r+dr, cc=c+dc; while(ic(rr,cc)&&t[rr*8+cc]===0){ nor.push({yol:[[r,c],[rr,cc]],alinan:[]}); if(Math.abs(v)!==2) break; rr+=dr; cc+=dc; } } }
  if(al.length){ const mx=Math.max(...al.map(h=>h.alinan.length)); return al.filter(h=>h.alinan.length===mx); } return nor; }
function uygula(t,h){ const t2=t.slice(), [r0,c0]=h.yol[0], [r1,c1]=h.yol[h.yol.length-1]; let v=t2[r0*8+c0]; t2[r0*8+c0]=0; h.alinan.forEach(([r,c])=>t2[r*8+c]=0);
  if(v===1&&r1===0) v=2; if(v===-1&&r1===7) v=-2; t2[r1*8+c1]=v; return t2; }
function deger(t){ let s=0; for(let i=0;i<64;i++){ const v=t[i]; if(!v) continue; const r=Math.floor(i/8); s+= v===1?10+(7-r)*.6 : v===-1?-(10+r*.6) : v===2?32 : -32; } return s; } // + beyaz lehine
function ara(t,d,a,bb,oy){ const H=tumHamle(t,oy); if(!H.length) return oy>0?-999-d:999+d; if(d===0) return deger(t);
  if(oy>0){ let e=-1e9; for(const h of H){ e=Math.max(e,ara(uygula(t,h),d-1,a,bb,-1)); a=Math.max(a,e); if(a>=bb) break; } return e; }
  let e=1e9; for(const h of H){ e=Math.min(e,ara(uygula(t,h),d-1,a,bb,1)); bb=Math.min(bb,e); if(a>=bb) break; } return e; }
function pc(){ const H=karistir(tumHamle(b,-1)); if(ayar.seviye==="kolay") return Math.random()<.6?H[0]:H.sort((x,y)=>y.alinan.length-x.alinan.length)[0];
  const D=ayar.seviye==="orta"?2:4; let en=1e9, sec=H[0]; for(const h of H){ const v=ara(uygula(b,h),D-1,-1e9,1e9,1); if(v<en){ en=v; sec=h; } } return sec; }
function yeni(){ b=bas(); sira=1; secili=null; son=[]; bitti=false; sessiz=0; sonucGizle(); document.querySelectorAll("#mod button").forEach(x=>x.classList.toggle("secili",x.dataset.m===mod)); hamleler=tumHamle(b,1); ciz(); }
const ad=p=>mod==="pc"?(p>0?"Sen (beyaz)":"Bilgisayar (siyah)"):(p>0?"Beyaz":"Siyah");
function ciz(){
  const hedefler=secili===null?[]:hamleler.filter(h=>h.yol[0][0]*8+h.yol[0][1]===secili).map(h=>{ const e=h.yol[h.yol.length-1]; return e[0]*8+e[1]; });
  const zorunlu=hamleler.length&&hamleler[0].alinan.length?new Set(hamleler.map(h=>h.yol[0][0]*8+h.yol[0][1])):new Set();
  $("dm").innerHTML=b.map((v,i)=>{ const r=Math.floor(i/8), c=i%8; const cls=[(r+c)%2?"k":"a"]; if(son.includes(i)) cls.push("son"); if(hedefler.includes(i)) cls.push("hedef"); if(i===secili) cls.push("secili"); if(zorunlu.has(i)&&!bitti&&!(mod==="pc"&&sira<0)) cls.push("zorunlu");
    return `<button class="${cls.join(" ")}" data-i="${i}" aria-label="${"ABCDEFGH"[c]}${8-r}">${v?`<span class="tas ${v>0?"b":"s"}">${Math.abs(v)===2?"♛":""}</span>`:""}</button>`; }).join("");
  $("dm").querySelectorAll("button").forEach(x=>x.onclick=()=>tik(+x.dataset.i));
  $("sira").textContent=bitti?"":(mod==="pc"&&sira<0?"Bilgisayar düşünüyor…":"Sıra: "+ad(sira)+(zorunlu.size?" · alma zorunlu":""));
  $("s1").textContent=b.filter(v=>v>0).length; $("s2").textContent=b.filter(v=>v<0).length; $("s3").textContent=ist.kaz; $("s4").textContent=ist.oyn; }
function tik(i){ if(bitti||(mod==="pc"&&sira<0)) return;
  if(secili!==null){ const h=hamleler.find(h=>h.yol[0][0]*8+h.yol[0][1]===secili&&(h.yol[h.yol.length-1][0]*8+h.yol[h.yol.length-1][1])===i); if(h) return oyna(h); }
  secili=hamleler.some(h=>h.yol[0][0]*8+h.yol[0][1]===i)?i:null; ciz(); }
function oyna(h){ b=uygula(b,h); son=h.yol.map(([r,c])=>r*8+c); sessiz=h.alinan.length?0:sessiz+1; sira=-sira; secili=null; hamleler=tumHamle(b,sira);
  if(!hamleler.length) return bitir(-sira); if(sessiz>=80) return bitir(0);
  ciz(); if(mod==="pc"&&sira<0) setTimeout(()=>oyna(pc()),380); }
function bitir(k){ bitti=true; ist.oyn++; if(mod==="pc"&&k>0) ist.kaz++; depo("ist",ist); ciz();
  sonucGoster(k===0?"Berabere 🤝":mod==="pc"?(k>0?"Kazandın! 🏆":"Bilgisayar kazandı"):ad(k)+" kazandı! 🏆", `Kalan taşlar: beyaz ${b.filter(v=>v>0).length} – siyah ${b.filter(v=>v<0).length}`); }
document.querySelectorAll("#mod button").forEach(x=>x.onclick=()=>{ mod=x.dataset.m; depo("mod",mod); yeni(); });
document.addEventListener("keydown",e=>{ if(!P.acik()&&e.key==="Enter"&&bitti) yeni(); });
$("sonraki").onclick=yeni;
$("paylasAc").onclick=()=>P.ac({baslik:["DAMA"], alt:(mod==="pc"?"Bilgisayara karşı · "+SEVAD[ayar.seviye]:"İki kişilik"), kutular:[[b.filter(v=>v>0).length,"Beyaz"],[b.filter(v=>v<0).length,"Siyah"],[ist.kaz,"Kazanılan"]], davet:"Bir el dama?",
  metin:`7yirmi4 Dama ⚪⚫ ${bitti?"Oyun bitti":"Oynuyorum"}: beyaz ${b.filter(v=>v>0).length} – siyah ${b.filter(v=>v<0).length}\nSen de oyna 👉 ${SITE}`});
seviyeKur(yeni); yeni();
"""
seo = '''  <h2>Türk daması oyna</h2>
  <p>Kahvehanelerin ve aile sofralarının vazgeçilmezi <strong>Türk daması</strong>, bilgisayara karşı ya da aynı cihazda iki kişilik. Her oyuncunun 16 taşı vardır; taşlar ileri ve yana doğru hareket eder, rakip taşın üzerinden atlayarak onu alır. Son sıraya ulaşan taş "dama" olur ve bütün tahtada istediği kadar ilerleyebilir.</p>
  <h2>Kurallar</h2>
  <ol><li>Taşlar bir kare ileri ya da sağa-sola hareket eder; geri gidemez. Çapraz hareket yoktur.</li><li>Rakip taş hemen önündeyse ya da yanındaysa ve arkası boşsa üzerinden atlayarak alınır. Alma zorunludur; alabilecek taşlar kırmızı çerçeveyle gösterilir.</li><li>Bir hamlede birden fazla taş alınabiliyorsa en çok taşı alan yol seçilmek zorundadır.</li><li>Rakibin son sırasına ulaşan taş dama (♛) olur. Dama yatay ve dikeyde istediği kadar ilerler, uzaktaki taşı da alabilir; geri yönde de hareket edebilir.</li><li>Rakibinin tüm taşlarını alan ya da onu hamle yapamaz duruma düşüren kazanır.</li></ol>
  <h2>Seviyeler ve modlar</h2>
  <ul><li><strong>Acemi:</strong> Bilgisayar çoğunlukla rastgele oynar.</li><li><strong>Usta:</strong> İki hamle ileriyi hesaplar.</li><li><strong>Uzman:</strong> Dört hamle ileriyi hesaplar, taş kaybetmemeye çalışır.</li><li><strong>İki kişilik:</strong> Aynı telefonda ya da bilgisayarda sırayla oynayın.</li></ul>
  <h2>Nasıl oynanır?</h2>
  <p>Oynatmak istediğin taşa dokun; gidebileceği kareler yeşil noktayla gösterilir. Noktaya dokunduğunda hamle yapılır. Çoklu almada taşın son varacağı kareye dokunman yeterli.</p>'''
sss = [("Türk daması ile İngiliz daması farkı nedir?", "Türk damasında taşlar çapraz değil, ileri ve yana hareket eder; tahtadaki 64 karenin hepsi kullanılır ve her oyuncunun 16 taşı vardır."),
       ("Alma zorunlu mu?", "Evet. Alma varsa yapılmak zorundadır ve birden fazla seçenek varsa en çok taşı alan yol seçilir."), ("Dama iki kişilik oynanır mı?", "Evet. İki kişilik modunda aynı cihazda sırayla oynarsınız.")]
yaz("dama", sayfa("dama", "Dama", "Dama Oyna – Türk Daması (Bilgisayara Karşı ve 2 Kişilik) Ücretsiz | 7yirmi4",
    "Türk daması oyna: bilgisayara karşı 3 seviye ya da 2 kişilik. Zorunlu alma, çoklu alma ve dama kuralları. Telefonda ve bilgisayarda ücretsiz dama oyunu.",
    "dama, dama oyna, türk daması, dama oyunu, 2 kişilik dama, bilgisayara karşı dama, online dama, iki kişilik oyunlar",
    "Dama", "Türk daması: rakibin taşlarını al, damaya çık.", govde, seo, sss, js, "Strateji"))
