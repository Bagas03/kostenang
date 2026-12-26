const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
let S,OFF=false,UJ=null,GD=true,busy=false,run=false;
const app=$('#app'),view=$('#view'),lay=$('#lay'),flt=$('#flt');
const fresh=()=>({scr:null,st:[],kos:'melati',fav:new Set(['hijau']),tipe:'putri',f:{t:'putri',d:1000,p:850,x:[]},sort:'dekat',q:'',pin:null,sv:null,sj:{m:'v'},ck:[],room:null,day:24,lama:6,pay:null,pq:false,fails:0,order:null,own:{d:'baru',n:'baru'},notif:[],faq:0,cat:null,hq:'',ruang:'ratna',chat:{ratna:[['a','Halo Mbak Dinda, ada yang bisa saya bantu?']],cs:[['a','Halo, ini CS KosTenang. Ada kendala apa?']]},tour:0,mute:false,err:'',kmr:[1,1,1,1,1,1,0,1,1,0,1,1],g:{},seen:new Set()});
const BG=new Set(['beranda','tur','pemilik','booking']);
/* ---- navigasi ---- */
let T=[];const later=(f,ms)=>{const t=setTimeout(()=>{T=T.filter(x=>x!==t);f()},ms);T.push(t)};
function show(id,anim='r'){
  stopPano();closeLay();const old=$$('.scr',view),el=document.createElement('section');
  el.className='scr '+(BG.has(id)?'bg ':'')+({r:'i-r',l:'i-l',f:'i-f',u:'i-u'}[anim]||'');el.dataset.s=id;S.scr=id;S.seen.add(id);el.innerHTML=V[id]();view.appendChild(el);
  setTimeout(()=>old.forEach(o=>o.remove()),anim?330:0);old.forEach(o=>o.setAttribute('inert',''));
  mount(id);note();guide();
}
function go(id,anim='r'){S.st.push(S.scr);show(id,anim)}
function back(){const p=S.st.pop();show(p||(S.scr==='dkos'||S.scr==='oprofil'?'pemilik':'beranda'),'l')}
function cur(){return view.lastElementChild}
function refresh(){const c=cur();if(!c)return;const keep=$$('[data-keep]',c).map(e=>[e.dataset.keep,e.scrollTop,e.scrollLeft]);c.className=c.className.replace(/i-[rlfu]/,'');c.innerHTML=V[S.scr]();keep.forEach(([k,t,l])=>{const e=$(`[data-keep="${k}"]`,c);if(e){e.style.scrollBehavior='auto';e.scrollTop=t;e.scrollLeft=l;e.style.scrollBehavior=''}});mount(S.scr,1);guide()}
function mount(id,again){
  if(id==='tur')coach();
  if(id==='pano'||id==='survei')startPano(id,again);
  if(id==='detail'){const g=$('#gal'),b=$('#db');g.addEventListener('scroll',()=>{const n=$('#gn');if(n)n.textContent=Math.round(g.scrollLeft/390)+1},{passive:true});const f=()=>{$('#dt')?.classList.toggle('solid',b.scrollTop>250);if(b.scrollTop>150&&!S.g.cost){S.g.cost=1}guide()};b.addEventListener('scroll',f,{passive:true});f()}
  if(id==='cari'){$('#q').addEventListener('input',e=>{S.q=e.target.value;S.pin=null;upCari()})}
  if(id==='bantuan'){$('#hq').addEventListener('input',e=>{S.hq=e.target.value;S.cat=null;S.faq=-1;const h=$('#hb'),t=document.createElement('div');t.innerHTML=V.bantuan();h.innerHTML=$('#hb',t).innerHTML})}
  if(id==='chat'){const c=$('#cb');c.scrollTop=c.scrollHeight}
  $$('.body',cur()).forEach(b=>b.addEventListener('scroll',()=>guide(),{passive:true}));
}
function upCari(){$('#chips').innerHTML=chipS();$('#map').innerHTML=mapS();$('#lst').innerHTML=listS();guide()}
/* ---- lapisan ---- */
function sheet(id,h){lay.innerHTML=`<div data-t="${id}" style="position:absolute;inset:0"><button class="obg" data-a="close" aria-label="Tutup"></button><div class="bs" role="dialog"><i class="grab"></i>${h}</div></div>`;guide()}
function closeLay(){lay.innerHTML=''}
function toast(t,i='check'){flt.innerHTML=`<div class="tst" role="status"><span>${ic(i,18,'#F5A623',2.4)}${t}</span></div>`;clearTimeout(toast.t);toast.t=setTimeout(()=>{if($('.tst',flt))flt.innerHTML=''},2300)}
function notify(i,t,s,a){S.notif.push({i,t,s,c:0,r:0});flt.innerHTML=`<button class="nfy" ${a?`data-a="${a}"`:'data-a="tutupN"'}>${ic(i,26,'#0E8A7E',2.1)}<div><b>${t}</b><span>${s}</span></div></button>`;clearTimeout(toast.t);toast.t=setTimeout(()=>{if($('.nfy',flt))flt.innerHTML=''},4200)}
function load(t,ms,f){lay.innerHTML=`<div class="ldr" role="status"><i class="spin"></i>${t}</div>`;busy=true;hideDot();later(()=>{busy=false;closeLay();f()},ms)}
function net(){if(!OFF)return true;toast('Butuh internet. Kode booking dan panduan tetap bisa dibuka.','wifi-off');return false}
/* ---- tur ---- */
const TUR=[['#sf','Mulai dari sini','Ketik nama kampus atau daerah. Hasilnya langsung urut dari yang terdekat.'],['#v1','Cari tanda ini','Kos bertanda Terverifikasi sudah dicek langsung oleh tim KosTenang.'],['.nav button:last-child','Bingung? Buka Profil','Pusat bantuan ada di sana, dan panduannya bisa dibaca tanpa internet.']];
const K1=()=>app.getBoundingClientRect().width/390;
const box=e=>{const a=app.getBoundingClientRect(),r=e.getBoundingClientRect(),k=K1();return{x:(r.left-a.left)/k,y:(r.top-a.top)/k,w:r.width/k,h:r.height/k}};
function coach(){const[s,t,p]=TUR[S.tour],e=$(s,cur());if(!e)return;const b=box(e),H=app.clientHeight,low=b.y>H*.6;
  lay.innerHTML=`<div data-t="tur" style="position:absolute;inset:0"><div class="hol" style="left:${b.x-6}px;top:${b.y-6}px;width:${b.w+12}px;height:${b.h+12}px"></div><div class="coach" style="${low?`bottom:${H-b.y+22}px`:`top:${b.y+b.h+22}px`}"><h4>${t}</h4><p>${p}</p><div class="cf"><span class="dots">${TUR.map((_,i)=>`<i class="${i===S.tour?'on':''}"></i>`).join('')}</span><button class="lnk" data-a="lewat">Lewati</button><button class="btn sm" data-a="tour">${S.tour===2?'Mengerti':'Lanjut'}</button></div></div></div>`;guide()}
/* ---- 360 ---- */
let P=null;
function startPano(id,again){const el=$('#pano',cur());el.append(LAYAR3);if(!P||!again)P={y:id==='survei'?-14:8,p:id==='survei'?-11:-5,z:430,to:null,t:performance.now(),call:again&&P?P.call:performance.now()};P.on=true;
  let d=null;el.onpointerdown=e=>{d={x:e.clientX,y:e.clientY,yy:P.y,pp:P.p};P.to=null;try{el.setPointerCapture(e.pointerId)}catch(_){}};
  el.onpointermove=e=>{if(!d)return;const k=K1();P.y=d.yy-(e.clientX-d.x)/k*.16;P.p=Math.max(-55,Math.min(55,d.pp+(e.clientY-d.y)/k*.16));P.moved=1};el.onpointerup=el.onpointercancel=()=>{d=null};
  const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
  const f=n=>{if(!P||!P.on||!el.isConnected)return;const t=n/1000;if(P.to){const q=Math.min(1,(n-P.to.s)/P.to.ms),e=q<.5?4*q*q*q:1-Math.pow(-2*q+2,3)/2;P.y=P.to.a+(P.to.y-P.to.a)*e;P.p=P.to.b+(P.to.p-P.to.b)*e;P.z=P.to.c+(P.to.z-P.to.c)*e-Math.sin(Math.PI*e)*40;if(q>=1){const c=P.to.cb;P.to=null;c&&c()}}
    const sy=calm?0:Math.sin(t/1.7)*.55+Math.sin(t*1.3)*.12,sp=calm?0:Math.sin(t/2.3)*.4;gambar360(P.y+sy,P.p+sp,P.z,390,app.clientHeight);
    const c=$('#clk');if(c){const s=(n-P.call)/1000|0;c.textContent=String(s/60|0).padStart(2,'0')+'.'+String(s%60).padStart(2,'0')}requestAnimationFrame(f)};requestAnimationFrame(f)}
function stopPano(){if(P)P.on=false}
/* arahkan kamera; sasaran diletakkan di tengah area yang tidak tertutup daftar cek */
function lihat(id,cb){const c=CEK.find(x=>x[0]===id),H=app.clientHeight,v=$('.vck',cur()),mid=v?((H<760?60:118)+box(v).y-58)/2:H/2-20,off=Math.atan((H/2-mid)/c[4])*180/Math.PI;let dy=((c[2]-P.y)%360+540)%360-180;P.to={s:performance.now(),ms:700+Math.abs(dy)*7,a:P.y,b:P.p,c:P.z,y:P.y+dy,p:c[3]-off,z:c[4],cb}}
/* ---- aksi ---- */
const ev=(n,a)=>{if(UJ)ujEv(n,a)};
const A={
back(){back()},close(){closeLay();guide()},tutupN(){flt.innerHTML=''},belum(){toast('Belum tersedia di prototipe.','info')},tunggu(){toast('Bu Ratna biasanya membalas dalam satu jam.','clock')},
go(id){if(id==='bantuan'){S.cat=null;S.hq='';S.faq=0}go(id,id==='pano'?'u':'r')},
tab(id){if(S.scr===id)return;S.st=[];if(id==='cari'){S.pin=null}show(id,'f')},
tour(){if(S.tour<2){S.tour++;coach()}else{A.lewat()}},lewat(){closeLay();S.scr='beranda';cur().dataset.s='beranda';S.seen.add('beranda');note();guide()},ulangTur(){S.st=[];S.tour=0;show('tur','f')},
mulaiCari(){S.pin=null;S.st=['beranda'];show('cari','r');if(!UJ&&!S.g.ft&&(S.f.t||S.f.d||S.f.p)){S.g.ft=1;toast('Filter terakhirmu dipasang lagi.','sliders-horizontal')}},
tipe(t){S.tipe=t;refresh()},hati(id){S.fav.has(id)?S.fav.delete(id):S.fav.add(id);refresh();toast(S.fav.has(id)?'Disimpan ke Favorit.':'Dihapus dari Favorit.','heart')},
fx(k){const f=S.f;if(k==='t')f.t=null;else if(k==='d')f.d=null;else if(k==='p')f.p=null;else f.x=f.x.filter(x=>x!==k);S.pin=null;upCari()},fclear(){S.f={t:null,d:null,p:null,x:[]};S.q='';refresh()},
pin(id){if(S.pin===id)return A.kos(id);S.pin=id;upCari();$('.li.hl')?.scrollIntoView({block:'nearest',behavior:'smooth'})},
kos(id){if(!net()&&id!=='melati')return;S.kos=id;if(id!=='melati')S.g.cost=1;go('detail');ev('detail',id)},
sort(){sheet('sort',`<h2>Urutkan</h2><div style="margin-top:12px">${Object.entries(SORT).map(([k,v])=>`<button class="opt ${S.sort===k?'on':''}" data-a="urut|${k}"><b>${v[0][0].toUpperCase()+v[0].slice(1)}</b><i></i></button>`).join('')}</div>`)},urut(k){S.sort=k;closeLay();upCari()},
filter(){const f=S.f,o=(k,v,t)=>`<button class="c ${f[k]===v?'on':''}" data-a="fs|${k}|${v}">${t}</button>`;sheet('filter',`<h2>Filter</h2><h3>Tipe kos</h3><div class="tms">${o('t','putri','Putri')}${o('t','putra','Putra')}${o('t','campur','Campur')}</div><h3>Jarak maksimal ke kampus</h3><div class="tms">${o('d',500,'500 m')}${o('d',1000,'1 km')}${o('d',2000,'2 km')}</div><h3>Harga per bulan di bawah</h3><div class="tms">${o('p',700,'Rp700 rb')}${o('p',850,'Rp850 rb')}${o('p',1000,'Rp1 jt')}</div><h3>Fasilitas</h3><div class="tms">${Object.entries(FAC).map(([k,v])=>`<button class="c ${f.x.includes(k)?'on':''}" data-a="ff|${k}">${v[1]}</button>`).join('')}</div>${btn('close','Lihat '+hasil().length+' kos')}`)},
fs(k,v){v=k==='t'?v:+v;S.f[k]=S.f[k]===v?null:v;S.pin=null;upCari();A.filter()},ff(k){const x=S.f.x;S.f.x=x.includes(k)?x.filter(y=>y!==k):[...x,k];upCari();A.filter()},
gal(d){$('#gal').scrollBy({left:390*d,behavior:'smooth'})},verif(){sheet('info',`<h2>Apa arti Terverifikasi?</h2><p>Tim KosTenang sudah datang ke lokasi, memotret kamarnya, dan mencocokkan alamat, pemilik, serta rincian biaya. Tanggal pengecekan ditulis supaya kamu tahu datanya masih baru.</p>${btn('close','Mengerti')}`)},
tanya(){S.ruang='ratna';go('chat')},cs(){S.ruang='cs';go('chat')},ruang(w){S.ruang=w;go('chat')},
kirim(t){if(!net())return;const c=S.chat[S.ruang];if(c.some(m=>m[0]==='t'))return;c.push(['b',t],['t','sedang mengetik...']);refresh();const R={'Masih ada kamar kosong?':'Masih Mbak, sisa dua: 2A dan 2D.','Listrik sudah termasuk?':'Sudah. WiFi, listrik, dan air sudah masuk harga sewa.','Bisa survei lewat video call?':'Bisa. Pilih jadwalnya di halaman kos, nanti saya tunjukkan kamarnya.','DP saya belum masuk':'Tenang, uangnya tidak hilang. Saya cek dulu ya. Sementara itu, jangan bayar dua kali.','Cara membatalkan pesanan':'Buka Profil, Pesanan saya, lalu Batalkan pesanan. DP kembali penuh sampai 7 hari sebelum masuk.','Kamar tidak sesuai foto':'Jangan tekan Kamar sesuai. Kirim fotonya ke sini, DP masih kami tahan.'};later(()=>{c.pop();c.push(['a',R[t]||'Baik, saya bantu.']);if(S.scr==='chat')refresh()},1100)},
jadwal(){const j=S.sj;sheet('jadwal',`<h2>Jadwalkan survei</h2><p>Pilih waktu yang cocok. Bu Ratna akan menyetujuinya.</p><div class="seg" style="margin-top:14px">${[['v','Video call'],['l','Datang langsung']].map(([i,t])=>`<button data-a="sjm|${i}" class="${j.m===i?'on':''}">${t}</button>`).join('')}</div><h3>Hari</h3><div class="hs days">${JDW.map(([h,d])=>`<button data-a="sjd|${d}" class="${j.d===d?'on':''}"><span>${h}</span><b>${d}</b></button>`).join('')}</div><h3>Jam</h3><div class="tms">${JAM.map(([t,o])=>`<button data-a="${o?'sjt|'+t:'penuh'}" class="${o?j.t===t?'on':'':'no'}">${t}</button>`).join('')}</div>${btn('sjsend','Kirim permintaan',j.d&&j.t?'':'dis')}`)},
sjm(m){S.sj.m=m;A.jadwal()},sjd(d){S.sj.d=+d;A.jadwal()},sjt(t){S.sj.t=t;A.jadwal()},penuh(){miss();toast('Jam itu sudah dipesan orang lain.','info')},
sjsend(){if(!S.sj.d||!S.sj.t){miss();return toast('Pilih hari dan jamnya dulu.','info')}if(!net())return;const h=JDW.find(x=>x[1]===S.sj.d)[0];S.sv={h,d:S.sj.d,t:S.sj.t,s:'menunggu'};closeLay();refresh();ev('jadwal',S.sj.d);if(UJ&&UJ.done)return;toast('Permintaan terkirim ke Bu Ratna.','check');busy=true;hideDot();later(()=>{busy=false;S.sv.s='ok';notify('calendar','Bu Ratna menyetujui surveimu',`${HP[h]}, ${S.sv.d} Agustus, pukul ${S.sv.t} WIB`);if(S.scr==='detail')refresh()},1900)},
call(){if(!net())return;P=null;go('survei','u');cap('Assalamualaikum Mbak Dinda. Ini kamar 2A, silakan dilihat.')},
lihat(id){lihat(id)},cek(id){if(id===undefined){return A.cekBayar()}lihat(id,()=>{if(!S.ck.includes(id)){S.ck.push(id);const b=$(`[data-a="cek|${id}"]`);b&&b.classList.add('on');const n=$('#ckn');n&&(n.textContent=S.ck.length+' dari 5')}busy=false;guide()});busy=true;hideDot();cap(CEK.find(x=>x[0]===id)[5])},
mic(){S.mute=!S.mute;const b=$('[data-a="mic"]');b.classList.toggle('mt',S.mute);b.innerHTML=ic(S.mute?'mic-off':'mic',24,'currentColor',2.2)},putar(){P.to={s:performance.now(),ms:1200,a:P.y,b:P.p,c:P.z,y:P.y+90,p:-4,z:430}},foto(){const f=document.createElement('div');f.className='flash';cur().appendChild(f);setTimeout(()=>f.remove(),420);toast('Foto tersimpan di catatan survei.','camera')},
tutup(){S.sv=S.sv||{h:'Min',d:16,t:'10.00'};S.sv.s='selesai';back();sheet('ringkas',`<h2>Survei selesai</h2><p>${S.ck.length} dari 5 hal sudah kamu cek bersama Bu Ratna.</p><div style="margin-top:12px">${CEK.map(c=>{const o=S.ck.includes(c[0]);return`<p style="display:flex;gap:10px;align-items:center;font-weight:600;padding:6px 0;color:${o?'#12292B':'#56676B'}">${ic(o?'circle-check':'circle',20,o?'#0E8A7E':'#A9B8BB',2.2)}${c[1]}${o?'':', belum dicek'}</p>`}).join('')}</div>${btn('pesan','Pesan kamar ini')}${btn('close','Pikir dulu','out')}`)},
pesan(){S.err='';go('pesan')},room(n){if(KAMAR.find(k=>k[0]===n)[1]==='no'){S.err=`Kamar ${n} sudah terisi. Pilih kamar yang berwarna putih.`;S.g.occ=1;refresh();miss(1);$('.plan').classList.add('shk');return}S.room=n;S.err='';refresh()},tgl(n){S.day=+n;refresh()},lama(n){S.lama=+n;refresh()},
toData(){if(!S.room){S.err='Pilih satu kamar kosong dulu.';miss();return refresh()}go('data')},toBayar(){S.pq=false;go('bayar')},q(){S.pq=!S.pq;S.g.q=1;refresh()},pay(p){S.pay=p;refresh()},
bayar(){if(!S.pay){miss();return toast('Pilih cara bayar dulu.','info')}if(!net())return;if(S.pay==='qris'){sheet('qris',`<h2>Pindai untuk membayar</h2><p>Buka aplikasi bank atau dompet digital, lalu pindai kode ini.</p><div style="display:flex;justify-content:center;margin:18px 0 6px">${QR.replace(/width="\d+" height="\d+"/,'width="190" height="190"')}</div><p style="text-align:center;font-weight:700;color:#12292B">Rp200.000, menunggu pembayaran</p><p style="text-align:center">Contoh untuk prototipe, bukan kode bayar asli.</p>`);busy=true;hideDot();later(()=>{busy=false;if(lay.firstElementChild)A.lunas()},2300)}else if(S.pay==='saldo')load('Memproses pembayaran',1300,()=>A.lunas());else sheet('va',`<h2>Nomor virtual account</h2><p>Transfer tepat Rp200.000 ke nomor ini sebelum pukul 23.59.</p><p style="font-size:26px;font-weight:800;color:#12292B;margin-top:14px">8808 0000 2417</p>${btn('vaok','Saya sudah transfer')}`)},
vaok(){load('Menunggu konfirmasi bank',1500,()=>{S.fails=Math.max(1,S.fails);go('gagal')})},cekBayar(){if(!net())return;load('Mengecek lagi',1200,()=>{S.fails++;refresh();const a=$('.adp');a&&a.scrollIntoView({block:'end',behavior:'smooth'})})},ganti(){S.pay=null;S.g.gt=1;back()},
lunas(){S.order={k:S.kos,r:S.room||'2A',d:S.day,s:'menunggu'};S.own.d='baru';S.notif.push({i:'shield-check',t:'DP Rp200.000 ditahan Bayar Aman',s:'Kode booking KT-2417',c:0,r:0});S.st=['beranda'];show('booking','u');ev('booking')},
simpan(){toast('Kode tersimpan dan bisa dibuka tanpa internet.','download')},
lapor(){S.ruang='cs';S.chat.cs.push(['b','Kamar tidak sesuai foto'],['a','Baik, kirim fotonya ke sini. DP Rp200.000 masih kami tahan sampai laporannya selesai dicek.']);go('chat')},
batal(){sheet('batal',`<h2>Batalkan pesanan?</h2><p>Kamar ${S.order.r} akan dibuka lagi untuk orang lain. DP Rp200.000 kembali penuh karena masih lebih dari 7 hari sebelum tanggal masuk.</p>${btn('yaBatal','Ya, batalkan','red')}${btn('close','Tidak jadi','out')}`)},yaBatal(){if(!net())return;closeLay();S.order=null;S.room=null;S.pay=null;S.fails=0;S.own.d='baru';S.st=[];show('beranda','f');toast('Pesanan dibatalkan. DP kembali dalam 1 hari kerja.');ev('batal')},
checkin(){S.order.s='masuk';refresh();$('.scr .body').scrollTop=0;toast('DP diteruskan ke Bu Ratna.','key-round')},
lihatPemilik(){S.st=[];show('pemilik','f');toast('Sekarang kamu melihat sebagai Bu Ratna.','arrow-left-right')},terima(){if(!net())return;S.own.d='ok';if(S.order)S.order.s='ok';refresh();toast('Pesanan Dinda diterima.')},tolak(){toast('Di prototipe, coba Terima pesanan.','info')},setuju(){S.own.n='ok';refresh();toast('Jadwal survei Nabila disetujui.')},
kembaliDinda(){S.st=['beranda'];if(S.order){show('booking','f');if(S.order.s==='ok')notify('list-checks','Pesananmu diterima','Bu Ratna menerima pesanan kamar '+S.order.r)}else show('beranda','f')},stat(i){S.kmr[i]=S.kmr[i]?0:1;refresh();toast('Status kamar diperbarui.')},
cat(c){S.cat=S.cat===c?null:c;S.hq='';S.faq=-1;refresh()},faq(i){S.faq=S.faq===+i?-1:+i;refresh()},
banding(){const L=[...S.fav].slice(0,2).map(i=>K[i]),r=(t,f)=>`<tr><td>${t}</td>${L.map(k=>`<td>${f(k)}</td>`).join('')}</tr>`;sheet('banding',`<h2>Bandingkan kos</h2><table class="cmp" style="margin-top:12px"><tr><td></td>${L.map(k=>`<th>${k.n}</th>`).join('')}</tr>${r('Harga',k=>rp(k.p*1000))}${r('Jarak',k=>km(k.d))}${r('Nilai',k=>cm(k.r)+' ('+k.u+')')}${r('Kamar mandi',k=>k.fac.includes('kmd')?'Di dalam':'Bersama')}${r('Sisa kamar',k=>k.left)}</table>${btn('close','Tutup')}`)}
};
function cap(t){const c=$('#cap');if(!c)return;c.innerHTML=`<span>${t}</span>`;clearTimeout(cap.t);cap.t=setTimeout(()=>{const x=$('#cap');if(x)x.innerHTML=''},5200)}
/* ---- salah tekan ---- */
function miss(soft){if(UJ&&UJ.on)ujMiss()}
let dn=null;app.addEventListener('pointerdown',e=>{dn=[e.clientX,e.clientY]},true);
app.addEventListener('click',e=>{
  if(e.target.closest('#cover'))return;const t=e.target.closest('[data-a]');if(t&&(t.tagName==='BUTTON'||t.getAttribute('role')==='button')){if(busy&&!t.closest('#flt')&&!/mic|foto|putar|tutup/.test(t.dataset.a))return;const[n,...a]=t.dataset.a.split('|');(A[n]||A.belum)(...a);return}
  if(e.target.closest('input,label,.pano'))return;if(dn&&Math.hypot(e.clientX-dn[0],e.clientY-dn[1])>8)return;
  if(UJ)miss();else{app.classList.add('hint');setTimeout(()=>app.classList.remove('hint'),650)}});
app.addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&e.target.getAttribute('role')==='button'&&e.target.tagName!=='BUTTON'){e.preventDefault();e.target.dispatchEvent(new MouseEvent('click',{bubbles:true}))}});
/* ---- pemandu ---- */
function next(){
  if(busy)return null;const g=S.g,s=S.scr,L=lay.firstElementChild,t=L&&L.dataset.t,a=x=>`[data-a="${x}"]`;
  if(t==='tur')return{s:a('tour'),stop:1};
  if(t==='jadwal')return S.sj.d!==16?{s:a('sjd|16')}:!S.sj.t?{s:a('sjt|10.00')}:{s:a('sjsend'),stop:1};
  if(t==='ringkas')return{s:'.bs '+a('pesan'),stop:1};if(t==='va')return{s:a('vaok'),stop:1};if(t==='qris'||t==='ldr')return null;if(t)return{s:'.bs '+a('close')};
  switch(s){
  case'beranda':return{s:'#sf',stop:1};
  case'cari':return S.f.d?{s:a('fx|d'),stop:1}:{s:a('kos|melati'),stop:1};
  case'detail':if(S.kos!=='melati')return{s:a('back')};if(!g.cost)return{scroll:'.cost',set:'cost',stop:1};if(!S.sv)return{s:a('jadwal'),stop:0};if(S.sv.s==='menunggu')return null;if(S.sv.s==='ok')return{s:a('call'),stop:1};return{s:'.cta '+a('pesan'),stop:1};
  case'survei':for(const c of['jendela','km','kunci'])if(!S.ck.includes(c))return{s:a('cek|'+c),stop:1};return{s:a('tutup'),stop:1};
  case'pesan':return!g.occ?{s:a('room|2B'),stop:1}:!S.room?{s:a('room|2A')}:{s:a('toData'),stop:1};
  case'data':return{s:a('toBayar'),stop:1};
  case'bayar':if(!g.q)return{s:a('q'),stop:1};if(!S.fails)return S.pay!=='va'?{s:a('pay|va')}:{s:a('bayar'),stop:1};return S.pay!=='qris'?{s:a('pay|qris')}:{s:a('bayar'),stop:1};
  case'gagal':return S.fails<2?{s:a('cek'),stop:1}:{s:a('ganti')};
  case'booking':if(!S.order)return null;return S.order.s==='menunggu'?{s:a('lihatPemilik'),stop:1}:{s:'.cta '+a('go|bantuan'),stop:1};
  case'pemilik':return S.order&&S.own.d==='baru'?{s:a('terima'),stop:1}:S.order?{s:a('kembaliDinda'),stop:1}:null;
  case'bantuan':return OFF?{s:a('go|panduan'),stop:1}:{ctl:'off',stop:1};
  case'panduan':return null;
  }return $(a('back'),cur())?{s:a('back'),stop:1}:$(a('tab|beranda'),cur())?{s:a('tab|beranda'),stop:1}:null}
const dot=$('#gdot'),gs=$('#gscr');
function hideDot(){dot.style.display='none';gs.style.display='none'}
function vis(e){const b=box(e),H=app.clientHeight;let lo=0,hi=H;const p=e.closest('.body,.bs');if(p){const c=box(p);lo=c.y;hi=c.y+c.h}const m=b.y+b.h/2;return m<lo+4?-1:(m>hi-10||(b.h<140&&b.y+b.h>hi+8))?1:0}
function guide(){cancelAnimationFrame(guide.r);guide.r=requestAnimationFrame(()=>{setTimeout(place,60)});clearTimeout(guide.t);guide.t=setTimeout(place,380)}
function place(){
  $$('.pulse').forEach(x=>x.classList.remove('pulse'));if(!GD||UJ)return hideDot();const n=next();if(!n)return hideDot();
  if(n.ctl){hideDot();$$('[data-c="off"]').forEach(x=>x.classList.add('pulse'));return}
  const e=$(n.s||n.scroll,lay.firstElementChild||cur());if(!e)return hideDot();const v=vis(e);
  if(v){dot.style.display='none';gs.style.display='flex';gs.innerHTML=ic(v>0?'arrow-down':'arrow-up',17,'#12292B',2.6)+(v>0?'Geser ke bawah':'Geser ke atas');return}
  gs.style.display='none';if(n.scroll){if(n.set&&!S.g[n.set]){S.g[n.set]=1;guide()}return hideDot()}
  const b=box(e),li=e.classList.contains('li'),svg=e.tagName==='g',sm=b.w<=56&&b.h<=70;let x=b.x+b.w-(b.w>150?26:8),y=b.y+b.h-4;if(li){x=b.x+b.w-20;y=b.y+26}else if(svg){x=b.x+b.w-16;y=b.y+b.h-14}else if(sm){x=b.x+b.w-4;y=b.y+b.h-4}else if((e.dataset.a||'').startsWith('cek|')){x=b.x+8;y=b.y+b.h/2}dot.style.display='block';dot.style.left=Math.min(374,x)+'px';dot.style.top=y+'px'}
const wait=ms=>new Promise(r=>setTimeout(r,ms));
async function play(){
  if(UJ||run||busy)return;if($('#msh').classList.contains('on'))$('#msh').classList.remove('on');run=true;document.body.classList.add('jalan');
  try{for(let i=0;i<14;i++){let w=0;while(busy&&w<60){await wait(100);w++}const n=next();if(!n){if(!i&&S.scr==='panduan')toast('Demo selesai. Tekan Ulangi dari awal untuk mengulang.');break}
    if(n.ctl){setOff(true);break}
    const e=$(n.s||n.scroll,lay.firstElementChild||cur());if(!e)break;if(vis(e)){e.scrollIntoView({block:'center',behavior:'smooth'});await wait(750)}
    if(n.scroll){S.g[n.set]=1;guide();if(n.stop)break;continue}
    place();await wait(i?620:260);dot.classList.remove('hit');void dot.offsetWidth;dot.classList.add('hit');await wait(220);if(!e.isConnected)break;e.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true}));if(n.stop)break;await wait(480)}}
  finally{run=false;document.body.classList.remove('jalan');guide()}}
/* ---- lompat ke layar ---- */
function jump(id){if(UJ)return;T.forEach(clearTimeout);T=[];busy=false;flt.innerHTML='';const g=S.g;S.kos='melati';S.st=['beranda'];S.err='';
  if(id==='tur'){S.tour=0;S.st=[]}if(id==='cari'){S.f={t:'putri',d:1000,p:850,x:[]};S.q='';S.pin=null;S.g.ft=1}if(id==='survei'){S.sv=S.sv||{h:'Min',d:16,t:'10.00',s:'ok'};S.st=['beranda','detail'];P=null}if(id==='detail')S.st=['beranda','cari'];
  if(id==='pesan'){S.room=null;S.g.occ=0;S.st=['beranda','detail']}if(['bayar','gagal','booking','pemilik'].includes(id))S.room=S.room||'2A';if(id==='bayar'){S.pay=null;S.pq=false;S.g.q=0;S.fails=0;S.st=['beranda','detail','pesan']}
  if(id==='gagal'){S.fails=1;S.pay='va';S.st=['beranda','detail','pesan','bayar']}if(id==='booking'||id==='pemilik'){S.order=S.order||{k:'melati',r:'2A',d:24,s:'menunggu'};if(S.order.k!=='melati')S.order={k:'melati',r:'2A',d:24,s:'menunggu'};S.own.d=S.order.s==='menunggu'?'baru':'ok'}
  if(id==='bantuan'){S.cat=null;S.hq='';S.faq=0;S.st=['beranda']}show(id,'f');if(id==='survei')cap('Assalamualaikum Mbak Dinda. Ini kamar 2A, silakan dilihat.')}
function restart(){T.forEach(clearTimeout);T=[];busy=false;run=false;flt.innerHTML='';lay.innerHTML='';view.innerHTML='';if(OFF)setOff(false);S=fresh();const sp=document.createElement('div');sp.className='spl';sp.innerHTML=logo(92).replace('fill="#0E8A7E"','fill="#0A5A53"')+'KosTenang';view.appendChild(sp);S.scr='tur';note();hideDot();busy=true;later(()=>{busy=false;sp.remove();show('tur','f')},1000)}
function setOff(v){OFF=v;$$('[data-c="off"]').forEach(b=>b.setAttribute('aria-pressed',v));if(S&&S.scr&&V[S.scr]&&!['survei','pano','tur'].includes(S.scr))refresh();if(v)toast('Internet dimatikan. Coba buka panduan.','wifi-off')}
/* ---- panel penjelasan ---- */
const LIST=[['Layar utama',['beranda','cari','detail','survei','pesan','bayar','booking','pemilik']],['Dukungan pengguna',['tur','gagal','bantuan']]];
const lst=()=>LIST.map(([h,L])=>`<div class="lst"><h5>${h}</h5>${L.map(i=>`<button data-j="${i}" class="${S.scr===i?'on':''} ${S.seen.has(i)?'seen':''}"><b>${NOTE[i][0]}</b>${NOTE[i][1]}</button>`).join('')}</div>`).join('');
const ctl=m=>`<div class="ctl"><button class="main" data-c="next">${ic('step-forward',20,'#12292B',2.5)}Langkah berikutnya<kbd>&rarr;</kbd></button><button data-c="off" aria-pressed="${OFF}">${ic('wifi-off',19)}Tanpa internet<i class="sw"></i></button><button data-c="dot" aria-pressed="${GD}">${ic('pointer',19)}Titik pemandu<i class="sw"></i></button><button data-c="re">${ic('rotate-ccw',19)}Ulangi dari awal</button><button data-c="uji">${ic('clipboard-check',19)}Mode uji kegunaan</button>${document.fullscreenEnabled&&!m?`<button data-c="penuh">${ic('maximize',19)}Layar penuh</button>`:''}</div>`;
const layarPenuh=()=>{try{const r=document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();r&&r.catch&&r.catch(()=>{})}catch(_){}};
const noteH=()=>{const n=NOTE[S.scr]||NOTE.beranda;return`<div class="nt">${n[0]?`<div class="no">${n[0]}<span>nomor layar<br>di poster</span></div>`:''}<h1>${n[1]}</h1><div class="hr">Heuristik Nielsen<b>${n[2]}</b></div><p class="w">${n[3].replace(/check-in/g,'<span class="nb">check-in</span>')}</p><div class="try">${ic('pointer',20,'#F5A623',2.4)}<span>${n[4]}</span></div></div>`};
function note(){if(UJ)return ujPanel();const id=S.scr;if(note.l!==id){$('#nt').innerHTML=noteH();note.l=id}$('#rt').innerHTML=lst()+ctl();const n=NOTE[id]||NOTE.beranda;$('#mbar').innerHTML=`${n[0]?`<span class="n">${n[0]}</span>`:''}<span>${n[1]}</span><button data-c="next" aria-label="Lanjut">${ic('step-forward',18,'#F5A623',2.6)}Berikutnya</button><button data-c="info" aria-label="Info">${ic('info',18)}<span>Info</span></button>`}
document.addEventListener('click',e=>{const j=e.target.closest('[data-j]');if(j){$('#msh').classList.remove('on');return jump(j.dataset.j)}const c=e.target.closest('[data-c]');if(!c)return;const k=c.dataset.c;
  if(k==='next')play();else if(k==='penuh')layarPenuh();else if(k==='off'){setOff(!OFF);guide()}else if(k==='dot'){GD=!GD;$$('[data-c="dot"]').forEach(b=>b.setAttribute('aria-pressed',GD));place()}else if(k==='re'){$('#msh').classList.remove('on');restart()}else if(k==='uji'){$('#msh').classList.remove('on');ujMulai()}
  else if(k==='info'){$('#msh').innerHTML=`<button class="x" data-c="tutup" aria-label="Tutup">${ic('x',22,'#fff',2.4)}</button>${noteH()}${lst()}${ctl(1)}${$('.who').outerHTML}`;$('#msh').classList.add('on')}else if(k==='tutup')$('#msh').classList.remove('on');else if(U[k])U[k](c.dataset.v)});
document.addEventListener('keydown',e=>{if(UJ||/INPUT|TEXTAREA/.test(document.activeElement?.tagName||''))return;const k=e.key;if(k==='ArrowRight'||k==='PageDown'){e.preventDefault();play()}else if(k==='ArrowLeft'||k==='PageUp'){e.preventDefault();const o=LIST.flatMap(x=>x[1]),i=o.indexOf(S.scr);jump(i>0?o[i-1]:S.st[S.st.length-1]&&o.includes(S.st[S.st.length-1])?S.st[S.st.length-1]:'beranda')}else if(k==='f'||k==='F'){layarPenuh()}});
/* ---- ukuran ---- */
function fit(){const m=innerWidth<900,r=document.documentElement.style;app.classList.toggle('real',m);document.body.classList.toggle('mob',m);if(m){const b=$('#mbar').offsetHeight||46,k=innerWidth/390;r.setProperty('--mb',b+'px');r.setProperty('--k',k);r.setProperty('--ah',Math.ceil((innerHeight-b)/k)+'px')}else{r.setProperty('--k',Math.min(1.08,(innerHeight-36)/868).toFixed(4))}guide();if(S&&S.scr==='tur'&&lay.firstElementChild?.dataset.t==='tur')coach()}
addEventListener('resize',fit);
