/* Mayorga mockup runtime — vanilla JS */
(function(){
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const P=h=>PRODUCTS.find(p=>p.h===h),money=n=>'$'+(+n).toFixed(2);
const LS=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch(e){return d}},SV=(k,v)=>localStorage.setItem(k,JSON.stringify(v));
let cart=LS('mcart',null);if(!cart){cart=[{h:'artesano-blend',size:'12oz',grind:'Whole Bean',qty:1,sub:false}];SV('mcart',cart)}
let wish=LS('mwish',['cubanoroast','muy-macho']);
const stars=r=>{const f=Math.floor(r),h=r-f>=.5;return '★'.repeat(f)+(h?'⯪':'')+'☆'.repeat(5-f-(h?1:0))};
const imgOf=p=>p.imgs[0];
function pricing(p,size){return p.sp&&p.sp[size]!=null?p.sp[size]:p.price}
function defSize(p){return p.sizes.includes('12oz')?'12oz':(p.sizes[0]||'')}

/* ---- gate ---- */
function h53(s,seed=0){let h1=0xdeadbeef^seed,h2=0x41c6ce57^seed;for(let i=0;i<s.length;i++){const c=s.charCodeAt(i);h1=Math.imul(h1^c,2654435761);h2=Math.imul(h2^c,1597334677)}
h1=Math.imul(h1^(h1>>>16),2246822507)^Math.imul(h2^(h2>>>13),3266489909);h2=Math.imul(h2^(h2>>>16),2246822507)^Math.imul(h1^(h1>>>13),3266489909);return 4294967296*(2097151&h2)+(h1>>>0)}
if(localStorage.mgate_ok===String(GATE))document.body.classList.remove('locked');
function tryGate(){if(h53($('#gpw').value)===GATE){localStorage.mgate_ok=String(GATE);document.body.classList.remove('locked')}else $('#ger').textContent='Incorrect password'}
$('#gbtn').onclick=tryGate;$('#gpw').addEventListener('keydown',e=>e.key==='Enter'&&tryGate());

/* ---- viewport toggle ---- */
const setMob=m=>{document.body.classList.toggle('mobile',m);$('#vm').classList.toggle('on',m);$('#vd').classList.toggle('on',!m);localStorage.mview=m?1:0;sizeHeader()};
$('#vm').onclick=()=>setMob(true);$('#vd').onclick=()=>setMob(false);if(localStorage.mview==='1')document.body.classList.add('mobile'),$('#vm').classList.add('on'),$('#vd').classList.remove('on');

/* ---- cards ---- */
function card(p,opts={}){const w=wish.includes(p.h);const lbl=(p.from_||p.sizes.length>1?'From ':'')+money(p.price);
return `<div class="card" data-h="${p.h}"><button class="heart" data-wish="${p.h}" aria-label="Wishlist">${w?'♥':'♡'}</button>${opts.badge?`<span class="badge">${opts.badge}</span>`:''}
<a class="ph" href="product.html?h=${p.h}"><img loading="lazy" src="${imgOf(p)}" alt="${p.t}"></a><h3>${p.t}</h3><div class="sub">${p.roast}</div>
<div class="rt"><span class="stars">${stars(p.rating)}</span> ${p.rating} (${p.reviews})</div><div class="price">${lbl}</div>
<button class="btn sm" data-quick="${p.h}">Add to cart</button></div>`}
function fill(el){const l=el.dataset.list.split(',').map(P).filter(Boolean);el.innerHTML=l.map(p=>card(p)).join('')}
function railDots(rail,dots){const n=Math.max(1,Math.ceil(rail.scrollWidth/rail.clientWidth));dots.innerHTML=Array.from({length:Math.min(n,8)},(_,i)=>'<i></i>').join('');const upd=()=>{const i=Math.round(rail.scrollLeft/rail.clientWidth);$$('i',dots).forEach((d,k)=>d.classList.toggle('on',k===i))};rail.onscroll=upd;upd();$$('i',dots).forEach((d,i)=>d.onclick=()=>rail.scrollTo({left:i*rail.clientWidth,behavior:'smooth'}))}

/* ---- header sizing for sticky sub-nav ---- */
function sizeHeader(){const h=$('header.site');if(!h)return;document.documentElement.style.setProperty('--hh',h.offsetHeight+'px');pdpSpy&&pdpSpy.layout()}
let pdpSpy=null;

/* ---- overlay mgmt ---- */
const ov=$('#ov');
function openOv(el){ov.classList.add('open');el.classList.add('open')}
function closeAll(){$$('.open').forEach(e=>e.classList.remove('open'));$$('.story .sc').forEach(()=>{});storyStop()}
ov.onclick=closeAll;document.addEventListener('keydown',e=>e.key==='Escape'&&closeAll());
function toast(t){const e=$('#toast');e.textContent=t;e.style.display='block';clearTimeout(toast.t);toast.t=setTimeout(()=>e.style.display='none',1800)}

/* ---- cart ---- */
const lineKey=l=>[l.h,l.size,l.grind,l.sub].join('|');
const lp=l=>{const p=P(l.h);let v=pricing(p,l.size);return l.sub?v*.9:v};
const total=()=>cart.reduce((s,l)=>s+lp(l)*l.qty,0);
function addCart(l){const k=lineKey(l),e=cart.find(x=>lineKey(x)===k);e?e.qty+=l.qty:cart.push(l);SV('mcart',cart);renderCart();openCartDrawer()}
function renderCart(){const n=cart.reduce((s,l)=>s+l.qty,0);$('#ccnt').textContent=n;$('#wcnt').textContent=wish.length;
 const t=total(),left=Math.max(0,45-t);
 const body=$('#cbody');
 body.innerHTML=`<div class="free">${left>0?`You’re <b>${money(left)}</b> away from free shipping!`:'🎉 You’ve unlocked free shipping!'}<div class="bar"><i style="width:${Math.min(100,t/45*100)}%"></i></div></div>`+
 (cart.length?cart.map((l,i)=>{const p=P(l.h);return `<div class="ci"><img src="${imgOf(p)}" alt=""><div><b>${p.t}</b><small>${l.size||''}${l.grind?' · '+l.grind:''}${l.sub?' · Subscribe &amp; save':''}</small><br>
 <div class="qty"><button data-q="${i}" data-d="-1">−</button><span>${l.qty}</span><button data-q="${i}" data-d="1">+</button></div><div style="margin-top:6px"><button class="lnk" data-edit="${i}">Edit options</button><button class="lnk" data-save="${i}">Save for later</button></div></div><button class="x" style="font-size:20px" data-rm="${i}" aria-label="Remove">×</button></div>`}).join(''):'<p style="text-align:center;padding:30px 0">Your cart is empty.</p>')+
 `<h3 style="font-size:22px;margin:22px 0 10px">You might like</h3><div class="rail small">${['muy-macho','buenosdias','winterblend','guatemala'].map(h=>P(h)).map(p=>`<div class="card"><a class="ph" href="product.html?h=${p.h}"><img src="${imgOf(p)}" alt=""></a><h3>${p.t}</h3><button class="btn sm" style="padding:6px 12px;font-size:11px;margin-top:6px" data-quick="${p.h}">Add</button></div>`).join('')}</div>`;
 $('#cfoot').innerHTML=`<div class="coupon"><input placeholder="Discount code" id="cpn"><button class="btn sm ghost" id="cpb">Apply</button></div><a class="btn block" href="#" id="chk">Checkout @ ${money(t)}</a>`;
 $('#cpb').onclick=()=>toast($('#cpn').value?'Code applied at checkout':'Enter a code');$('#chk').onclick=e=>{e.preventDefault();toast('Mockup — checkout disabled')}}
function openCartDrawer(){renderCart();openOv($('#cart'))}

/* ---- variant modal (single implementation) ---- */
function openQuick(h,edit){const p=P(h);let size=edit?edit.size:defSize(p),grind=edit?edit.grind:(p.grinds[0]||''),sub=false;
 const m=$('#qm');const draw=()=>{m.innerHTML=`<div class="qm"><div class="im"><img src="${imgOf(p)}" alt=""></div><div class="in"><button class="x" style="float:right" data-act="close">×</button><h3>${p.t}</h3><div class="rt"><span class="stars">${stars(p.rating)}</span> ${p.rating} (${p.reviews} reviews)</div><div class="price2" style="font-size:22px;font-weight:800;margin:6px 0 12px">${money(pricing(p,size)*(sub?.9:1))}</div>
 ${p.sizes.length>1?`<div class="lbl">Size</div><div class="opt">${p.sizes.map(s=>`<button class="${s===size?'on':''}" data-size="${s}">${s}</button>`).join('')}</div>`:''}
 ${p.grinds.length?`<div class="lbl">Grind</div><div class="opt">${p.grinds.map(s=>`<button class="${s===grind?'on':''}" data-grind="${s}">${s}</button>`).join('')}</div>`:''}
 <label class="sub-opt ${sub?'on':''}" data-sub><input type="checkbox" ${sub?'checked':''}> <span><b>Subscribe &amp; save 10%</b><br><small>Delivered on your schedule · cancel anytime</small></span></label>
 <button class="btn block" data-add>${edit?'Update cart':'Add to cart'}</button><p style="text-align:center;margin:12px 0 0"><a href="product.html?h=${p.h}" style="text-decoration:underline;font-weight:700">View full product details</a></p></div></div>`};
 draw();ov.classList.add('open');m.classList.add('open');
 m.onclick=e=>{const t=e.target.closest('[data-size],[data-grind],[data-sub],[data-add],[data-act]');if(!t)return;
  if(t.dataset.act==='close')return closeAll();if(t.dataset.size){size=t.dataset.size;draw()}else if(t.dataset.grind){grind=t.dataset.grind;draw()}
  else if('sub'in t.dataset){e.preventDefault();sub=!sub;draw()}
  else if('add'in t.dataset){m.classList.remove('open');if(edit){const l=cart[edit.i];Object.assign(l,{size,grind,sub});SV('mcart',cart);renderCart();openOv($('#cart'))}else{closeAll();addCart({h,size,grind,qty:1,sub})}}}}
window.openQuick=openQuick;

/* ---- mobile drawer (drill-down) ---- */
function buildMdr(){const m=$('#mdr');const roots=NAVSUBS;
 const pane=(id,cls,inner)=>`<div class="pane ${cls}" id="${id}">${inner}</div>`;
 let html=pane('mroot','root',`<div class="dh"><h3>Menu</h3><button class="x" data-act="close">×</button></div>`+roots.map((r,i)=>r[2].length?`<button class="row" data-drill="m${i}">${r[0]} <span>›</span></button>`:`<a class="row" href="${r[1]}">${r[0]}</a>`).join('')+'<a class="row" href="wishlist.html">Wishlist</a><a class="row" href="#">Account</a>');
 roots.forEach((r,i)=>{if(r[2].length)html+=pane('m'+i,'sub',`<button class="back" data-back>‹ All categories</button><a class="row" href="${r[1]}"><b>Shop all</b></a>`+r[2].map(s=>`<a class="row" href="${s[1]}">${s[0]}</a>`).join(''))});m.innerHTML=html;
 m.onclick=e=>{const d=e.target.closest('[data-drill]'),b=e.target.closest('[data-back]');if(d){$('#'+d.dataset.drill).classList.add('in');$('#mroot').classList.add('out')}if(b){$$('.pane.sub',m).forEach(x=>x.classList.remove('in'));$('#mroot').classList.remove('out')}}}
function openMenu(){$$('.pane.sub').forEach(x=>x.classList.remove('in'));$('#mroot').classList.remove('out');openOv($('#mdr'))}

/* ---- search ---- */
function openSearch(){openOv($('#search'));const r=$('#sres'),q=$('#sq');const show=()=>{const v=q.value.trim().toLowerCase();
 if(!v){r.innerHTML=`<h3 style="font-size:24px;margin:22px 0 8px">Popular searches</h3>${['Cubano','Decaf','Gift pack','Dark roast','Subscription','Light roast'].map(s=>`<a class="chip" href="#" data-s="${s}">${s}</a>`).join('')}<h3 style="font-size:24px;margin:24px 0 8px">Shop by roast</h3><div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px">${CATS.slice(4,8).map(c=>`<a href="collection.html?r=${CATQ[c[0]]}" class="ctile" style="flex:none"><div class="i"><img src="${P(c[2]).imgs[0]}" alt=""></div><div class="t"><b>${c[0]}</b><small>${c[1]}</small></div></a>`).join('')}</div>`;return}
 const hits=PRODUCTS.filter(p=>(p.t+' '+p.roast+' '+p.type).toLowerCase().includes(v)).slice(0,6);r.innerHTML=hits.length?`<div class="grid" style="grid-template-columns:repeat(3,1fr);margin-top:22px">${hits.map(p=>card(p)).join('')}</div>`:'<p style="margin-top:22px">No results.</p>'};
 q.oninput=show;show();setTimeout(()=>q.focus(),50);r.onclick=e=>{const s=e.target.closest('[data-s]');if(s){e.preventDefault();q.value=s.dataset.s;show()}}}

/* ---- recently bought popup ---- */
function rbp(){const e=$('#rbp');const names=['Maria in Orlando','Carlos in Tampa','Ana in Austin','Luis in Miami'];let i=0;
 const go=()=>{const p=PRODUCTS[(i*3)%8];e.innerHTML=`<img src="${imgOf(p)}" alt=""><div><b>${names[i%4]}</b> just bought<br>${p.t}</div>`;e.classList.add('show');setTimeout(()=>e.classList.remove('show'),4500);i++};setTimeout(go,5000);setInterval(go,22000)}

/* ---- stories ---- */
let storyT=null;function storyStop(){clearInterval(storyT)}
function openStory(h){const p=P(h);const frames=[...p.imgs.slice(0,2),...TESTI.slice(0,3).map(t=>'https://mayorgacoffee.com/cdn/shop/files/preview_images/'+t[0]),p.imgs[2]||p.imgs[0]].filter(Boolean);
 const caps=['Meet '+p.t,'Fresh roasted in Miami','Customer love','Café de olla, anyone?','Real farmers, real flavor','Made for your morning'];let i=0,t0=0;const el=$('#story');
 el.innerHTML=`<div class="sc"><div class="sbars">${frames.map(()=>'<i><b></b></i>').join('')}</div><button class="sx" data-act="close">×</button><div class="nv p"></div><div class="nv n"></div><div class="cap"><div class="head" style="font-size:26px;color:#fff">${p.t}</div><div id="scap"></div></div><div class="sb"><img src="${imgOf(p)}" alt=""><b>${p.t}<br><span style="font-weight:600">${money(p.price)}</span></b><button class="btn" data-quick="${p.h}">Add to cart</button><button class="btn ghost" data-quick="${p.h}" style="background:#fff">Buy now</button></div></div>`;
 const sc=$('.sc',el),bars=$$('.sbars b',el);const show=n=>{i=(n+frames.length)%frames.length;sc.style.backgroundImage=`url(${frames[i]})`;sc.style.backgroundColor=i<2?'#d9ceb5':'#111';$('#scap',el).textContent=caps[i]||'';bars.forEach((b,k)=>b.style.width=k<i?'100%':'0');t0=Date.now()};
 show(0);el.classList.add('open');storyStop();storyT=setInterval(()=>{const f=(Date.now()-t0)/3500;bars[i].style.width=Math.min(100,f*100)+'%';if(f>=1)show(i+1)},60);
 $('.nv.p',el).onclick=()=>show(i-1);$('.nv.n',el).onclick=()=>show(i+1)}

/* ---- global delegated clicks ---- */
document.addEventListener('click',e=>{const t=e.target.closest('[data-act],[data-quick],[data-wish],[data-q],[data-rm],[data-edit],[data-save],[data-scroll],[data-strip],[data-story]');if(!t)return;
 const a=t.dataset.act;
 if(a==='cart')openCartDrawer();else if(a==='menu')openMenu();else if(a==='search')openSearch();else if(a==='close')closeAll();else if(a==='filter')openFilterSheet();
 else if(t.dataset.quick){e.preventDefault();const was=$('#story.open');if(was)was.classList.remove('open'),storyStop();openQuick(t.dataset.quick)}
 else if(t.dataset.wish){e.preventDefault();const h=t.dataset.wish;wish=wish.includes(h)?wish.filter(x=>x!==h):[...wish,h];SV('mwish',wish);$$(`[data-wish="${h}"]`).forEach(b=>b.textContent=wish.includes(h)?'♥':'♡');renderCart();if(document.body.dataset.pg==='wish')initWish()}
 else if(t.dataset.q!==undefined){const l=cart[+t.dataset.q];l.qty+=+t.dataset.d;if(l.qty<1)cart.splice(+t.dataset.q,1);SV('mcart',cart);renderCart()}
 else if(t.dataset.rm!==undefined){cart.splice(+t.dataset.rm,1);SV('mcart',cart);renderCart()}
 else if(t.dataset.save!==undefined){const l=cart.splice(+t.dataset.save,1)[0];if(!wish.includes(l.h))wish.push(l.h);SV('mwish',wish);SV('mcart',cart);renderCart();toast('Saved for later')}
 else if(t.dataset.edit!==undefined){const i=+t.dataset.edit,l=cart[i];openQuick(l.h,{i,size:l.size,grind:l.grind})}
 else if(t.dataset.scroll){const r=t.parentElement.querySelector('.shop-rail');r.scrollBy({left:t.dataset.scroll*r.clientWidth*.8,behavior:'smooth'})}
 else if(t.dataset.strip){const r=$('#cstrip');r.scrollBy({left:400,behavior:'smooth'})}
 else if(t.dataset.story)openStory(t.dataset.story)});
$('#qm').addEventListener('click',e=>e.stopPropagation());

/* ---- HOME ---- */
window.initHome=function(){document.body.dataset.pg='home';$$('[data-list]').forEach(fill);
 const hero=$('#hero'),sl=$('.slides',hero),dots=$$('.dots i',hero);let i=0;const go=n=>{i=(n+dots.length)%dots.length;sl.style.transform=`translateX(-${i*100}%)`;dots.forEach((d,k)=>d.classList.toggle('on',k===i))};dots.forEach((d,k)=>d.onclick=()=>go(k));go(0);setInterval(()=>go(i+1),5500);
 railDots($('#best'),$('#bestdots'));
 $('#brew').innerHTML=[...TESTI,...TESTI].map(([th,q,h],k)=>{const p=P(h);return `<div class="rv"><div class="v" style="background-image:url(https://mayorgacoffee.com/cdn/shop/files/preview_images/${th})" data-story="${h}"></div><q>“${q}”</q><div class="mini"><img src="${imgOf(p)}" alt=""><div><b>${p.t}</b>${money(pricing(p,'12oz'))}</div><button class="btn" data-quick="${h}">+ Add</button></div></div>`}).join('');
 const br=$('#brew');br.addEventListener('scroll',()=>{const half=br.scrollWidth/2;if(br.scrollLeft>=half)br.scrollLeft-=half},{passive:true});
 $('#napv').onclick=()=>toast('Video plays on the live site');}

/* ---- PLP ---- */
window.initPLP=function(){document.body.dataset.pg='plp';const q=new URLSearchParams(location.search);let r=q.get('r')||'',sort='feat';const grid=$('#grid');
 const tr=$('#cstrip'),tiles=CATS.map(c=>`<a class="ctile" href="collection.html${CATQ[c[0]]?'?r='+CATQ[c[0]]:''}"><div class="i"><img src="${P(c[2]).imgs[0]}" alt=""></div><div class="t"><b>${c[0]}</b><small>${c[1]}</small></div></a>`).join('');tr.innerHTML=tiles+tiles;
 tr.addEventListener('scroll',()=>{const w=tr.scrollWidth/2;if(tr.scrollLeft>=w)tr.scrollLeft-=w},{passive:true});
 const FILT=[['','All'],['Light','Light'],['Medium','Medium'],['Dark','Dark'],['Very','Very Dark'],['Decaf','Decaf'],['Gift','Gift Packs'],['Subscription','Subscriptions']];
 const match=p=>{if(!r)return !['Gift Pack','Coffee'].includes('')&&true;const t=(p.t+' '+p.roast+' '+p.type).toLowerCase();
  if(r==='Gift')return /gift/.test(t);if(r==='Subscription')return /subscription/.test(t);if(r==='Decaf')return /decaf/.test(t);if(r==='Origin')return ['guatemala','bolivia','nicaragua','hondurascapucas','peru-amazonas','colombia-santamaria','elsalvador'].includes(p.h);
  if(r==='Very')return /very dark/.test(t);return t.includes(r.toLowerCase())&&!/very dark/.test(t)||(r==='Dark'&&/very dark/.test(t))};
 const draw=()=>{let l=PRODUCTS.filter(match);if(sort==='pa')l.sort((a,b)=>a.price-b.price);if(sort==='pd')l.sort((a,b)=>b.price-a.price);if(sort==='rt')l.sort((a,b)=>b.rating-a.rating);
  grid.innerHTML=l.map((p,i)=>`${card(p,{badge:i<2&&!r?'Best Seller':''})}`).join('')||'<p>No products.</p>';$('#ccount').textContent=l.length+' products';
  const name=(FILT.find(f=>f[0]===r)||['','All Coffee'])[1];$('#ctitle').textContent=r?name+' Coffee'.replace('Coffee Packs','').replace(/^(Gift Packs|Subscriptions) Coffee$/,'$1'):'All Coffee';$('#cname').textContent=$('#ctitle').textContent;
  $('#chips').innerHTML=FILT.map(f=>`<span class="chip ${f[0]===r?'on':''}" data-f="${f[0]}">${f[1]}</span>`).join(' ');$('#achips').innerHTML=r?`<span class="chip on" data-f="">${name} ×</span>`:'';
  $$('[data-f]').forEach(c=>c.onclick=()=>{r=c.dataset.f;closeAll();draw()})};
 $('#sort').onchange=e=>{sort=e.target.value;draw()};draw();window.openFilterSheet=()=>{const s=$('#sheet');s.innerHTML=`<div class="dh" style="padding:0 0 10px"><h3>Filter &amp; sort</h3><button class="x" data-act="close">×</button></div><div class="lbl">Roast</div><div style="margin:8px 0 16px">${FILT.map(f=>`<span class="chip ${f[0]===r?'on':''}" data-f="${f[0]}">${f[1]}</span> `).join('')}</div><div class="lbl">Sort</div><select id="sort2" style="width:100%;margin:8px 0 16px;padding:12px;border-radius:99px;border:1px solid #d3c6a9"><option value="feat">Featured</option><option value="pa">Price: low to high</option><option value="pd">Price: high to low</option><option value="rt">Top rated</option></select><button class="btn block" data-act="close">Show results</button>`;
  $('#sort2').value=sort;$('#sort2').onchange=e=>{sort=e.target.value;draw()};$$('[data-f]',s).forEach(c=>c.onclick=()=>{r=c.dataset.f;draw();window.openFilterSheet()});openOv(s)}}

/* ---- PDP ---- */
window.initPDP=function(){document.body.dataset.pg='pdp';const h=new URLSearchParams(location.search).get('h')||'cubanoroast',p=P(h)||P('cubanoroast');document.title=p.t+' — Mayorga Coffee';$('#pcrumb').textContent=p.t;
 let size=defSize(p),grind=p.grinds[0]||'',sub=false,qty=1,cur=0;const el=$('#pdp');
 const draw=()=>{const pr=pricing(p,size)*(sub?.9:1);el.innerHTML=`<div class="pdp"><div class="gal"><div class="thumbs" id="thumbs">${p.imgs.map((s,i)=>`<img src="${s}" class="${i===cur?'on':''}" data-i="${i}" alt="">`).join('')}</div><div class="mainimg" id="mainimg"><img src="${p.imgs[cur]}" alt=""><button class="sring" data-story="${p.h}" aria-label="Stories">▶</button></div></div>
 <div class="sticky-pdp"><div class="rt"><span class="stars">${stars(p.rating)}</span> ${p.rating} · ${p.reviews} reviews</div><h1>${p.t}</h1><div style="color:#8a6a5c;font-weight:700">${p.roast} · Organic · Specialty grade</div><div class="price2">${money(pr)}</div>
 ${p.sizes.length>1?`<div class="lbl">Size</div><div class="opt">${p.sizes.map(s=>`<button class="${s===size?'on':''}" data-size="${s}">${s}</button>`).join('')}</div>`:''}
 ${p.grinds.length?`<div class="lbl">Grind</div><div class="opt">${p.grinds.map(s=>`<button class="${s===grind?'on':''}" data-grind="${s}">${s}</button>`).join('')}</div>`:''}
 <div class="sub-opt ${!sub?'on':''}" data-pay="0"><b>One-time purchase</b><span style="margin-left:auto;font-weight:800">${money(pricing(p,size))}</span></div><div class="sub-opt ${sub?'on':''}" data-pay="1"><span><b>Subscribe &amp; save 10%</b><br><small>Free shipping · skip or cancel anytime</small></span><span style="margin-left:auto;font-weight:800">${money(pricing(p,size)*.9)}</span></div>
 <div style="display:flex;gap:10px;margin:16px 0"><div class="qty" style="margin:0"><button data-pq="-1">−</button><span>${qty}</span><button data-pq="1">+</button></div><button class="btn" style="flex:1" id="atc">Add to cart · ${money(pr*qty)}</button><button class="btn ghost" data-wish="${p.h}" style="padding:12px 16px">${wish.includes(p.h)?'♥':'♡'}</button></div>
 <p style="font-size:13px;color:#8a6a5c">✓ Free shipping over $45 &nbsp; ✓ Roasted fresh in Miami &nbsp; ✓ USDA Organic</p></div></div>`;sizeThumbs()};
 const sizeThumbs=()=>{const m=$('#mainimg'),t=$('#thumbs');if(m&&t&&innerWidth>760)setTimeout(()=>t.style.maxHeight=m.clientHeight+'px',30)};
 el.onclick=e=>{const t=e.target.closest('[data-i],[data-size],[data-grind],[data-pay],[data-pq],#atc');if(!t)return;if(t.dataset.i){cur=+t.dataset.i}else if(t.dataset.size)size=t.dataset.size;else if(t.dataset.grind)grind=t.dataset.grind;else if(t.dataset.pay)sub=t.dataset.pay==='1';else if(t.dataset.pq)qty=Math.max(1,qty+ +t.dataset.pq);else if(t.id==='atc'){addCart({h:p.h,size,grind,qty,sub});return}draw()};draw();addEventListener('resize',sizeThumbs);
 const clean=p.body.replace(/<br\s*\/?>/g,' ');
 $('#sec-details').innerHTML=`<h2>Details</h2><div style="max-width:820px">${clean||'<p>Organic specialty-grade coffee, roasted fresh in Miami.</p>'}</div>`;
 $('#sec-faq').innerHTML=`<h2>FAQs</h2><div class="acc" style="max-width:820px">${[['Is this coffee organic?','Yes — USDA Organic certified and tested free of mold &amp; mycotoxins.'],['How fresh is it?','Roasted to order in Miami and shipped within days.'],['Can I skip or cancel a subscription?','Anytime, from your account — no fees.'],['Do you ship free?','Free shipping on orders over $45.']].map(f=>`<details><summary>${f[0]}</summary><p>${f[1]}</p></details>`).join('')}</div>`;
 $('#sec-reviews').innerHTML=`<h2>Reviews</h2><div style="display:flex;gap:30px;align-items:center;flex-wrap:wrap"><div><div class="head" style="font-size:64px">${p.rating}</div><div class="stars" style="font-size:20px">${stars(p.rating)}</div><div>${p.reviews} reviews</div></div><div style="flex:1;min-width:260px">${[['Smooth and rich — my daily cup!',5],['Arrived fresh, great aroma.',5],['Love the subscription discount.',4]].map(r=>`<div style="background:#fffaf0;border:1px solid #d3c6a9;border-radius:10px;padding:12px 16px;margin:8px 0"><span class="stars">${stars(r[1])}</span> <b>Verified buyer</b><br>${r[0]}</div>`).join('')}</div></div>`;
 $('#like').innerHTML=PRODUCTS.filter(x=>x.h!==p.h&&x.type===p.type).slice(0,8).map(x=>card(x)).join('')||PRODUCTS.slice(0,8).map(x=>card(x)).join('');
 /* sticky ATC */
 const sat=$('#sat');sat.innerHTML=`<img src="${imgOf(p)}" alt=""><div class="meta"><b>${p.t}</b><div class="rt"><span class="stars">${stars(p.rating)}</span> ${p.rating} (${p.reviews}) · ${money(p.price)}</div></div><button class="btn" data-quick="${p.h}">Add to cart</button>`;
 /* sub-nav + scrollspy */
 const SEC=[['pdp','Overview'],['sec-details','Details'],['sec-faq','FAQs'],['sec-reviews','Reviews'],['sec-like','You May Like']];const nav=$('#psub'),inn=$('#psubin');inn.innerHTML=SEC.map(s=>`<a href="#${s[0]}" data-sec="${s[0]}">${s[1]}</a>`).join('');
 const off=()=>$('header.site').offsetHeight+(+getComputedStyle(document.documentElement).getPropertyValue('--barh').replace('px','')||38)+nav.offsetHeight+6;
 pdpSpy={layout(){nav.style.top=($('header.site').offsetHeight+38)+'px'}};
 inn.onclick=e=>{const a=e.target.closest('a');if(!a)return;e.preventDefault();const t=document.getElementById(a.dataset.sec);scrollTo({top:t.getBoundingClientRect().top+scrollY-off(),behavior:'smooth'})};
 const spy=()=>{const atc=$('#atc');const past=atc&&atc.getBoundingClientRect().bottom<0;nav.classList.toggle('show',scrollY>innerHeight*.7);sat.classList.toggle('show',past);pdpSpy.layout();
  let act=SEC[0][0];SEC.forEach(s=>{const t=document.getElementById(s[0]);if(t&&t.getBoundingClientRect().top<=off()+10)act=s[0]});
  $$('a',inn).forEach(a=>{const on=a.dataset.sec===act;if(on&&!a.classList.contains('on')){inn.scrollTo({left:a.offsetLeft-inn.clientWidth/2+a.offsetWidth/2,behavior:'smooth'})}a.classList.toggle('on',on)})};
 addEventListener('scroll',spy,{passive:true});spy();sizeHeader()}

/* ---- Wishlist ---- */
window.initWish=function(){document.body.dataset.pg='wish';const g=$('#wgrid');g.innerHTML=wish.length?wish.map(h=>P(h)).filter(Boolean).map(p=>card(p)).join(''):'<p>Your wishlist is empty. Tap ♡ on any product to save it.</p>'};

/* ---- boot ---- */
buildMdr();renderCart();rbp();sizeHeader();addEventListener('resize',sizeHeader);addEventListener('load',()=>{sizeHeader();if(location.hash==='#cart')openCartDrawer()});
})();
