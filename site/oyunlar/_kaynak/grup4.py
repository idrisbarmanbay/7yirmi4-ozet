from ek import *

# ======================= BALON PATLATMA =======================
govde = seviye("4 renk", "5 renk", "6 renk") + skor("Puan", "Bölüm", "En yüksek", "Atış") + '''  <style>
  .bp-kap{position:relative;width:min(100%,460px);margin:0 auto 10px;touch-action:none;user-select:none}
  #bp{display:block;width:100%;border-radius:14px;background:linear-gradient(#1b2a4a,#0d1424);cursor:crosshair}
  .bp-alt{display:flex;justify-content:space-between;align-items:center;gap:8px;margin:6px 0 0;font-size:13.5px;color:var(--soluk)}
  .bp-alt button{padding:7px 14px;border:1px solid var(--cizgi);background:var(--kart);color:var(--yazi);border-radius:999px;font-weight:700;cursor:pointer}
  </style>
  <section class="kart" aria-live="polite">
    <div class="bp-kap"><canvas id="bp" width="460" height="640" aria-label="Balon patlatma oyun alanı"></canvas></div>
    <div class="bp-alt"><span id="bilgi">Nişan al, bırak ve aynı renkten 3 balonu birleştir.</span><button id="degis">⇄ Balonu değiştir</button></div>
''' + sonuc("Yeni oyun →") + '''  </section>'''
js = SEV_JS + r"""
const RENKLER=["#ff3b47","#ffb703","#2ec4b6","#3a86ff","#9b5de5","#ff70a6"];
const NR={kolay:4,orta:5,zor:6}, INIS={kolay:7,orta:6,zor:5};
const cv=$("bp"), g=cv.getContext("2d"), W=cv.width, H=cv.height, COLS=11, R=W/(COLS*2), DY=R*Math.sqrt(3), MAXR=Math.floor((H-R*4.6)/DY);
let grid=[], kaydir=0, aci=-Math.PI/2, mermi=null, siradaki=0, sonraki=0, puan=0, bolum=1, atis=0, iska=0, bitti=false, dusenler=[], patlayan=[];
let ist=depo("ist")||{enYuksek:0};
const ofs=r=>((r+kaydir)%2)===1, sut=r=>ofs(r)?COLS-1:COLS;
const xy=(r,c)=>[R+c*2*R+(ofs(r)?R:0), R+r*DY];
function komsu(r,c){ const o=ofs(r), k=[[r,c-1],[r,c+1]]; const d=o?[c,c+1]:[c-1,c]; for(const rr of [r-1,r+1]) for(const cc of d) k.push([rr,cc]); return k.filter(([a,b])=>a>=0&&b>=0&&b<sut(a)); }
function renkSec(){ const v=new Set(); grid.forEach(s=>s.forEach(x=>{ if(x>=0) v.add(x); })); const l=[...v]; return l.length?l[Math.floor(Math.random()*l.length)]:Math.floor(Math.random()*NR[ayar.seviye]); }
function yeniSatir(){ kaydir^=1; grid.unshift([...Array(sut(0))].map(()=>Math.floor(Math.random()*NR[ayar.seviye]))); grid.length=Math.max(grid.length,MAXR+2); for(let r=0;r<grid.length;r++){ if(!grid[r]) grid[r]=[]; grid[r].length=sut(r); for(let c=0;c<sut(r);c++) if(grid[r][c]===undefined) grid[r][c]=-1; } }
function kur(){ grid=[]; kaydir=0; const n=Math.min(4+bolum,9); for(let r=0;r<MAXR+2;r++){ grid.push([...Array(sut(r))].map(()=>r<n?Math.floor(Math.random()*NR[ayar.seviye]):-1)); } siradaki=renkSec(); sonraki=renkSec(); mermi=null; iska=0; }
function yeni(){ puan=0; bolum=1; atis=0; bitti=false; sonucGizle(); kur(); skorYaz(); }
function skorYaz(){ if(puan>ist.enYuksek){ ist.enYuksek=puan; depo("ist",ist); } $("s1").textContent=puan; $("s2").textContent=bolum; $("s3").textContent=ist.enYuksek; $("s4").textContent=atis; }
const ATX=W/2, ATY=H-R*2.2;
function at(){ if(mermi||bitti) return; mermi={x:ATX,y:ATY,vx:Math.cos(aci)*R*0.9,vy:Math.sin(aci)*R*0.9,k:siradaki}; siradaki=sonraki; sonraki=renkSec(); atis++; skorYaz(); }
function yerlestir(m){
  let en=null; const r0=Math.max(0,Math.round((m.y-R)/DY));
  for(let r=Math.max(0,r0-1);r<=r0+1;r++){ if(!grid[r]) continue; for(let c=0;c<sut(r);c++){ if(grid[r][c]!==-1) continue; const [x,y]=xy(r,c);
      const bagli = r===0 || komsu(r,c).some(([a,b])=>grid[a]&&grid[a][b]>=0); if(!bagli) continue; const d=(x-m.x)**2+(y-m.y)**2; if(!en||d<en.d) en={r,c,d}; } }
  if(!en){ en={r:0,c:Math.max(0,Math.min(sut(0)-1,Math.round((m.x-R)/(2*R))))}; }
  grid[en.r][en.c]=m.k;
  // eşleşme
  const ayni=[], gor=new Set([en.r+","+en.c]), q=[[en.r,en.c]];
  while(q.length){ const [r,c]=q.pop(); ayni.push([r,c]); for(const [a,b] of komsu(r,c)){ const k=a+","+b; if(!gor.has(k)&&grid[a]&&grid[a][b]===m.k){ gor.add(k); q.push([a,b]); } } }
  if(ayni.length>=3){ ayni.forEach(([r,c])=>{ patlayan.push({p:xy(r,c),k:grid[r][c],t:0}); grid[r][c]=-1; }); puan+=ayni.length*10;
    // havada kalanlar
    const bag=new Set(), q2=[]; for(let c=0;c<sut(0);c++) if(grid[0][c]>=0){ bag.add("0,"+c); q2.push([0,c]); }
    while(q2.length){ const [r,c]=q2.pop(); for(const [a,b] of komsu(r,c)){ const k=a+","+b; if(!bag.has(k)&&grid[a]&&grid[a][b]>=0){ bag.add(k); q2.push([a,b]); } } }
    let dus=0; grid.forEach((s,r)=>s.forEach((x,c)=>{ if(x>=0&&!bag.has(r+","+c)){ const [px,py]=xy(r,c); dusenler.push({x:px,y:py,vy:0,k:x}); grid[r][c]=-1; dus++; } }));
    puan+=dus*20; if(dus) bildir(`+${ayni.length*10+dus*20} puan`);
  } else { iska++; if(iska>=INIS[ayar.seviye]){ iska=0; yeniSatir(); } }
  if(!grid.some(s=>s.some(x=>x>=0))){ puan+=500; bolum++; bildir("Bölüm "+bolum+" · +500"); kur(); }
  else if(grid.some((s,r)=>r>=MAXR&&s.some(x=>x>=0))){ bitti=true; sonucGoster("Oyun bitti 🎈", `Puan: ${puan} · Bölüm: ${bolum} · ${atis} atış`); }
  if(![...new Set(grid.flat().filter(x=>x>=0))].includes(siradaki)) siradaki=renkSec();
  if(![...new Set(grid.flat().filter(x=>x>=0))].includes(sonraki)) sonraki=renkSec();
  skorYaz();
}
function balon(x,y,k,rr=R){ const gr=g.createRadialGradient(x-rr*.35,y-rr*.35,rr*.15,x,y,rr); gr.addColorStop(0,"#fff"); gr.addColorStop(.25,RENKLER[k]); gr.addColorStop(1,RENKLER[k]+"cc");
  g.fillStyle=gr; g.beginPath(); g.arc(x,y,rr*.94,0,7); g.fill(); g.strokeStyle="rgba(0,0,0,.25)"; g.lineWidth=1; g.stroke(); }
function adim(){
  if(mermi){ for(let i=0;i<4;i++){ mermi.x+=mermi.vx/4; mermi.y+=mermi.vy/4;
      if(mermi.x<R){ mermi.x=R; mermi.vx*=-1; } if(mermi.x>W-R){ mermi.x=W-R; mermi.vx*=-1; }
      let carp = mermi.y<=R; if(!carp){ const r0=Math.max(0,Math.round((mermi.y-R)/DY)); for(let r=Math.max(0,r0-1);r<=r0+1&&!carp;r++){ if(!grid[r]) continue; for(let c=0;c<sut(r);c++){ if(grid[r][c]<0) continue; const [x,y]=xy(r,c); if((x-mermi.x)**2+(y-mermi.y)**2<(R*1.75)**2){ carp=true; break; } } } }
      if(carp){ const m=mermi; mermi=null; yerlestir(m); break; } } }
  dusenler.forEach(d=>{ d.vy+=0.6; d.y+=d.vy; }); dusenler=dusenler.filter(d=>d.y<H+R);
  patlayan.forEach(p=>p.t++); patlayan=patlayan.filter(p=>p.t<12);
  // çizim
  g.clearRect(0,0,W,H);
  g.fillStyle="rgba(255,255,255,.06)"; g.fillRect(0,R+MAXR*DY-R,W,2);
  grid.forEach((s,r)=>s.forEach((k,c)=>{ if(k>=0){ const [x,y]=xy(r,c); balon(x,y,k); } }));
  patlayan.forEach(p=>{ g.globalAlpha=1-p.t/12; balon(p.p[0],p.p[1],p.k,R*(1+p.t/10)); g.globalAlpha=1; });
  dusenler.forEach(d=>balon(d.x,d.y,d.k));
  if(!bitti){ g.setLineDash([6,8]); g.strokeStyle="rgba(255,255,255,.55)"; g.lineWidth=2; g.beginPath();
    let x=ATX, y=ATY, vx=Math.cos(aci), vy=Math.sin(aci); g.moveTo(x,y); for(let i=0;i<220&&y>R;i++){ x+=vx*4; y+=vy*4; if(x<R||x>W-R){ vx*=-1; g.lineTo(x,y); } } g.lineTo(x,y); g.stroke(); g.setLineDash([]); }
  if(mermi) balon(mermi.x,mermi.y,mermi.k);
  else if(!bitti) balon(ATX,ATY,siradaki);
  balon(ATX+R*3.2,ATY+R*.6,sonraki,R*.7); g.fillStyle="rgba(255,255,255,.6)"; g.font=`${Math.round(R*.7)}px sans-serif`; g.textAlign="center"; g.fillText("sıradaki",ATX+R*3.2,ATY+R*2.1);
  g.fillStyle="rgba(255,255,255,.55)"; g.textAlign="left"; g.fillText(`Tavan iniyor: ${INIS[ayar.seviye]-iska}`,R*.6,H-R*.6);
  requestAnimationFrame(adim);
}
function nisan(e){ const b=cv.getBoundingClientRect(); const x=(e.clientX-b.left)*W/b.width, y=(e.clientY-b.top)*H/b.height; let a=Math.atan2(y-ATY,x-ATX); if(a>-0.12) a=a>Math.PI/2? -Math.PI+0.12 : -0.12; if(a<-Math.PI+0.12) a=-Math.PI+0.12; aci=a; }
let basili=false;
cv.addEventListener("pointerdown",e=>{ basili=true; nisan(e); cv.setPointerCapture(e.pointerId); });
cv.addEventListener("pointermove",e=>{ if(basili||e.pointerType==="mouse") nisan(e); });
cv.addEventListener("pointerup",e=>{ if(!basili) return; basili=false; nisan(e); at(); });
document.addEventListener("keydown",e=>{ if(P.acik()) return; if(e.key==="ArrowLeft"){ aci=Math.max(-Math.PI+0.12,aci-0.06); e.preventDefault(); } if(e.key==="ArrowRight"){ aci=Math.min(-0.12,aci+0.06); e.preventDefault(); } if(e.key===" "||e.key==="ArrowUp"){ e.preventDefault(); at(); } if(e.key==="Enter"&&bitti) yeni(); });
$("degis").onclick=()=>{ if(mermi||bitti) return; [siradaki,sonraki]=[sonraki,siradaki]; };
$("sonraki").onclick=yeni;
$("paylasAc").onclick=()=>P.ac({baslik:["BALON","PATLATMA"], alt:SEVAD[ayar.seviye]+" seviye", kutular:[[puan,"Puan"],[bolum,"Bölüm"],[ist.enYuksek,"En yüksek"]], davet:"Benim puanımı geçebilir misin?",
  metin:`7yirmi4 Balon Patlatma 🎈 ${puan} puan, ${bolum}. bölüm!\nSen de dene 👉 ${SITE}`});
seviyeKur(yeni); yeni(); requestAnimationFrame(adim);
"""
seo = '''  <h2>Renkli balon patlatma oyunu</h2>
  <p>Aynı renkten en az üç balonu bir araya getirip patlattığın klasik bir <strong>balon patlatma</strong> (bubble shooter) oyunu. Ekranın altındaki balonu nişan alıp fırlat; aynı renkten balonlara değdiğinde üç ya da daha fazla balon bir araya gelirse hepsi patlar. Patlayan balonlara bağlı kalmayan balonlar da düşer ve ekstra puan kazandırır. Ücretsiz, indirme gerektirmez, telefonda ve bilgisayarda çalışır.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Parmağını ya da fareni oyun alanında gezdirerek nişan al; kesikli çizgi balonun gideceği yolu gösterir.</li><li>Parmağını kaldırdığında (ya da tıkladığında) balon fırlar. Yan duvarlardan seker.</li><li>Aynı renkten 3 veya daha fazla balon birleşince patlar: her balon 10 puan, düşen her balon 20 puan.</li><li>Patlatamadığın atışlar birikince tavan bir sıra aşağı iner. Balonlar alttaki çizgiye ulaşırsa oyun biter.</li><li>Tüm balonları temizlersen 500 puan bonusla bir sonraki bölüme geçersin.</li></ol>
  <h2>Seviyeler</h2>
  <p>Kolay seviyede 4, ortada 5, zorda 6 farklı renk vardır; zorda tavan daha sık iner. "Balonu değiştir" düğmesiyle sıradaki balonla elindeki balonun yerini değiştirebilirsin. Bilgisayarda sol/sağ ok tuşlarıyla nişan alıp boşlukla atabilirsin.</p>
  <h2>Taktikler</h2>
  <ul><li>Duvardan sektirerek ulaşılması zor köşelere balon gönder.</li><li>Üstteki balonları patlatmak, altlarındaki büyük grupları düşürür: tek atışta çok puan.</li><li>Sıradaki balonun rengine bakarak hamleni planla.</li></ul>'''
sss = [("Balon patlatma ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır; üyelik ya da indirme gerekmez."), ("Telefonda nasıl oynanır?", "Parmağını ekranda sürükleyerek nişan al, parmağını kaldırınca balon fırlar."),
       ("En yüksek puanım kaydediliyor mu?", "En yüksek puanın tarayıcında saklanır.")]
yaz("balon-patlatma", sayfa("balon-patlatma", "Balon Patlatma", "Balon Patlatma Oyunu Oyna – Renkli Balon Patlatma (Bubble Shooter) | 7yirmi4",
    "Renkli balon patlatma oyunu oyna: aynı renkten 3 balonu birleştir, patlat, bölüm atla. Bubble shooter, 3 seviye, telefonda dokunarak oyna. Ücretsiz ve sınırsız.",
    "balon patlatma, balon patlatma oyunu, renkli balon patlatma, bubble shooter, balon oyunu, balon patlatma oyna, ücretsiz balon oyunu",
    "Balon Patlatma", "Aynı renkten üç balonu birleştir, hepsini patlat.", govde, seo, sss, js, "Bulmaca"))

# ======================= SOS =======================
govde = seviye("8×8 · kolay rakip", "10×10 · orta rakip", "12×12 · zor rakip") + '''  <div class="kategoriler" id="mod"><button data-m="pc">Bilgisayara karşı</button><button data-m="iki">İki kişilik</button></div>
''' + skor("Sen", "Rakip", "Kazanılan", "Oynanan") + '''  <style>
  .sos-ust{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px;flex-wrap:wrap}
  .sira-g{font-weight:800;font-size:16px} .sira-g.p1{color:#d4121e} .sira-g.p2{color:#1f4fb5}
  .harf-sec{display:flex;gap:6px} .harf-sec button{width:56px;height:48px;border-radius:12px;border:2px solid var(--cizgi);background:var(--kart);color:var(--yazi);font-size:24px;font-weight:900;cursor:pointer}
  .harf-sec button.secili{background:var(--yazi);color:var(--zemin);border-color:var(--yazi)}
  .sos-kap{position:relative;width:min(100%,560px);margin:0 auto}
  .sos{display:grid;gap:3px;width:100%}
  .sos button{aspect-ratio:1;border:0;border-radius:6px;background:var(--zemin);border:1px solid var(--cizgi);font-size:clamp(13px,4vw,26px);font-weight:900;cursor:pointer;color:var(--yazi);padding:0}
  .sos button:disabled{cursor:default} .sos button.p1{color:#d4121e} .sos button.p2{color:#1f4fb5} .sos button.yeni{background:rgba(255,183,3,.25)}
  .sos-svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
  </style>
  <section class="kart" aria-live="polite">
    <div class="sos-ust"><span class="sira-g p1" id="sira">Sıra sende</span><div class="harf-sec"><button data-h="S" class="secili">S</button><button data-h="O">O</button></div></div>
    <div class="sos-kap"><div class="sos" id="sos"></div><svg class="sos-svg" id="cizgi"></svg></div>
    <p style="text-align:center;font-size:13px;color:var(--soluk);margin:8px 0 0">Harfi seç, kareye dokun. SOS yapan bir hamle daha oynar. Klavyede S ve O tuşları da çalışır.</p>
''' + sonuc("Yeni oyun →") + '''  </section>'''
js = SEV_JS + r"""
const N_={kolay:8,orta:10,zor:12}, YON=[[0,1],[1,0],[1,1],[1,-1]];
let mod=depo("mod")||"pc", N=6, tahta=[], sahip=[], cizgiler=[], sira=1, puan={1:0,2:0}, harf="S", bitti=false, kilit=false, son=-1;
let ist=depo("ist")||{kazanilan:0,oynanan:0};
const ad=p=>mod==="pc"?(p===1?"Sen":"Bilgisayar"):(p===1?"1. oyuncu":"2. oyuncu");
function sosBul(t,i,h){ // i hücresine h yazılırsa oluşan SOS üçlüleri
  const r=Math.floor(i/N), c=i%N, out=[], v=(rr,cc)=>(rr>=0&&cc>=0&&rr<N&&cc<N)?t[rr*N+cc]:"";
  for(const [dr,dc] of YON){
    if(h==="O"){ if(v(r-dr,c-dc)==="S"&&v(r+dr,c+dc)==="S") out.push([(r-dr)*N+c-dc,(r+dr)*N+c+dc]); }
    else for(const s of [1,-1]){ if(v(r+dr*s,c+dc*s)==="O"&&v(r+2*dr*s,c+2*dc*s)==="S") out.push([i,(r+2*dr*s)*N+c+2*dc*s]); }
  } return out; }
function hamleler(t){ const m=[]; t.forEach((x,i)=>{ if(!x){ m.push([i,"S"]); m.push([i,"O"]); } }); return m; }
function enIyiKazanc(t){ let en=0; for(const [i,h] of hamleler(t)){ const k=sosBul(t,i,h).length; if(k>en) en=k; } return en; }
function pcHamle(){
  const m=hamleler(tahta).map(([i,h])=>({i,h,k:sosBul(tahta,i,h).length})); const maxk=Math.max(...m.map(x=>x.k));
  const r=Math.random();
  if(ayar.seviye==="kolay"){ if(maxk>0&&r<.5) return m.filter(x=>x.k===maxk)[0]; return m[Math.floor(Math.random()*m.length)]; }
  if(maxk>0) return karistir(m.filter(x=>x.k===maxk))[0];
  const deg=karistir(m).map(x=>{ const t=tahta.slice(); t[x.i]=x.h; return {...x, rakip:enIyiKazanc(t)}; });
  const minr=Math.min(...deg.map(x=>x.rakip)); const guvenli=deg.filter(x=>x.rakip===minr);
  if(ayar.seviye==="orta"&&Math.random()<.3) return deg[0];
  return guvenli[0];
}
function yeni(){ N=N_[ayar.seviye]; tahta=Array(N*N).fill(""); sahip=Array(N*N).fill(0); cizgiler=[]; sira=1; puan={1:0,2:0}; bitti=false; kilit=false; son=-1; sonucGizle();
  document.querySelectorAll("#mod button").forEach(b=>b.classList.toggle("secili",b.dataset.m===mod)); $("sos").style.gridTemplateColumns=`repeat(${N},1fr)`;
  $("sos").innerHTML=tahta.map((_,i)=>`<button data-i="${i}" aria-label="Kare ${i+1}"></button>`).join("");
  $("sos").querySelectorAll("button").forEach(b=>b.onclick=()=>oyna(+b.dataset.i,harf,1)); ciz(); }
function skorYaz(){ $("s1").textContent=puan[1]; $("s2").textContent=puan[2]; $("s3").textContent=ist.kazanilan; $("s4").textContent=ist.oynanan;
  document.querySelector(".skor div:nth-child(1) span").textContent=ad(1); document.querySelector(".skor div:nth-child(2) span").textContent=ad(2); }
function ciz(){
  $("sos").querySelectorAll("button").forEach((b,i)=>{ b.textContent=tahta[i]; b.className=(sahip[i]===1?"p1":sahip[i]===2?"p2":"")+(i===son?" yeni":""); b.disabled=!!tahta[i]||bitti||kilit; });
  const kap=$("sos").getBoundingClientRect(), svg=$("cizgi"); svg.setAttribute("viewBox",`0 0 ${kap.width} ${kap.height}`);
  const mer=i=>{ const b=$("sos").children[i].getBoundingClientRect(); return [b.left-kap.left+b.width/2,b.top-kap.top+b.height/2]; };
  svg.innerHTML=cizgiler.map(([a,b,p])=>{ const [x1,y1]=mer(a),[x2,y2]=mer(b); return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${p===1?"#d4121e":"#1f4fb5"}" stroke-width="5" stroke-linecap="round" opacity=".55"/>`; }).join("");
  const s=$("sira"); s.textContent=bitti?"Oyun bitti":(mod==="pc"&&sira===2?"Bilgisayar düşünüyor…":"Sıra: "+ad(sira)); s.className="sira-g p"+sira; skorYaz(); }
function oyna(i,h,kim){
  if(bitti||tahta[i]||(kilit&&kim!=="pc")) return; const p=sira; const yeniS=sosBul(tahta,i,h);
  tahta[i]=h; sahip[i]=p; son=i; yeniS.forEach(([a,b])=>cizgiler.push([a,b,p])); puan[p]+=yeniS.length;
  if(!yeniS.length) sira=3-p; else if(yeniS.length) bildir(ad(p)+": +"+yeniS.length+" SOS");
  if(tahta.every(x=>x)){ bitti=true; kilit=false; ciz(); bitir(); return; }
  ciz();
  if(mod==="pc"&&sira===2){ kilit=true; ciz(); setTimeout(()=>{ const m=pcHamle(); kilit=false; oyna(m.i,m.h,"pc"); },550); }
}
function bitir(){ ist.oynanan++; let b; if(mod==="pc"){ if(puan[1]>puan[2]){ ist.kazanilan++; b="Kazandın! 🏆"; } else if(puan[1]<puan[2]) b="Bilgisayar kazandı"; else b="Berabere"; }
  else b=puan[1]===puan[2]?"Berabere":(puan[1]>puan[2]?"1. oyuncu kazandı! 🏆":"2. oyuncu kazandı! 🏆");
  depo("ist",ist); skorYaz(); sonucGoster(b, `${ad(1)} ${puan[1]} – ${puan[2]} ${ad(2)}`); }
document.querySelectorAll(".harf-sec button").forEach(b=>b.onclick=()=>{ harf=b.dataset.h; document.querySelectorAll(".harf-sec button").forEach(x=>x.classList.toggle("secili",x===b)); });
document.addEventListener("keydown",e=>{ if(P.acik()) return; const k=tr(e.key); if(k==="S"||k==="O") document.querySelector(`.harf-sec button[data-h="${k}"]`).click(); if(e.key==="Enter"&&bitti) yeni(); });
document.querySelectorAll("#mod button").forEach(b=>b.onclick=()=>{ mod=b.dataset.m; depo("mod",mod); yeni(); });
addEventListener("resize",ciz);
$("sonraki").onclick=yeni;
$("paylasAc").onclick=()=>P.ac({baslik:["S O S"], alt:(mod==="pc"?"Bilgisayara karşı · ":"İki kişilik · ")+SEVAD[ayar.seviye], kutular:[[puan[1],ad(1)],[puan[2],ad(2)],[ist.kazanilan,"Kazanılan"]], davet:"Bir SOS'a ne dersin?",
  metin:`7yirmi4 SOS oyunu: ${ad(1)} ${puan[1]} – ${puan[2]} ${ad(2)} ✏️\nSen de oyna 👉 ${SITE}`});
seviyeKur(yeni); yeni();
"""
seo = '''  <h2>SOS oyunu online</h2>
  <p>Okul sıralarında kâğıt kalemle oynanan klasik <strong>SOS oyunu</strong> artık tarayıcında. Sırayla kareli tahtaya S ya da O harfi yazılır; yatay, dikey ya da çapraz olarak S-O-S dizilimini tamamlayan oyuncu puan alır ve bir hamle daha oynar. Tahta dolduğunda en çok SOS yapan kazanır. Bilgisayara karşı ya da aynı cihazda arkadaşınla iki kişilik oynayabilirsin.</p>
  <h2>Nasıl oynanır?</h2>
  <ol><li>Üstten S ya da O harfini seç, sonra boş bir kareye dokun.</li><li>Yazdığın harfle yatay, dikey veya çapraz bir S-O-S oluşursa 1 puan alırsın; aynı hamlede birden fazla SOS oluşursa hepsi sayılır.</li><li>SOS yapan oyuncu tekrar oynar; yapamazsa sıra rakibe geçer.</li><li>Tüm kareler dolunca en çok puanı olan kazanır.</li></ol>
  <h2>Seviyeler ve modlar</h2>
  <ul><li><strong>Kolay:</strong> 8×8 tahta (64 kare), rakip çoğu zaman rastgele oynar.</li><li><strong>Orta:</strong> 10×10 tahta (100 kare), rakip SOS fırsatlarını kaçırmaz.</li><li><strong>Zor:</strong> 12×12 tahta (144 kare), rakip sana SOS fırsatı bırakmamaya çalışır.</li><li><strong>İki kişilik:</strong> Aynı telefon ya da bilgisayarda sırayla oynayın.</li></ul>
  <h2>SOS taktikleri</h2>
  <ul><li>Arasında bir boşluk olan iki S'nin yanına O koymak rakibe hazır puan verir; bu tür boşluklar bırakmamaya çalış.</li><li>"S _ _ S" dizilimi tehlikelidir: araya hangi harf gelse rakip bir sonraki hamlede SOS yapabilir.</li><li>Oyunun sonunda kalan kareleri sayarak rakibi fırsat vermek zorunda kalacağı duruma it.</li></ul>'''
sss = [("SOS oyunu kaç kişiyle oynanır?", "Bilgisayara karşı tek başına ya da aynı cihazda iki kişi oynayabilirsin."), ("SOS yapınca ne olur?", "1 puan alırsın ve bir hamle daha oynarsın. Bir hamlede birden fazla SOS oluşursa hepsi puan olarak sayılır."),
       ("Ücretsiz mi?", "Evet, ücretsiz ve sınırsızdır.")]
yaz("sos-oyunu", sayfa("sos-oyunu", "SOS Oyunu", "SOS Oyunu Oyna – Online S O S (Bilgisayara Karşı ve 2 Kişilik) | 7yirmi4",
    "Online SOS oyunu: S ve O harfleriyle SOS yap, puanı topla. Bilgisayara karşı 3 seviye ya da 2 kişilik oyna. Klasik kâğıt kalem oyunu telefonda, ücretsiz.",
    "sos oyunu, s o s oyunu, sos oyna, sos oyunu online, 2 kişilik oyunlar, kağıt kalem oyunları, bilgisayara karşı sos",
    "SOS Oyunu", "S ve O yaz, SOS'u tamamla, en çok puanı topla.", govde, seo, sss, js, "Bulmaca"))
