#!/usr/bin/env python3
"""Mayorga Coffee mockup generator. Run: python build_mockups.py  -> writes ./site/"""
import json, re, os, hashlib, urllib.request, concurrent.futures, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'site')
SRC = os.path.join(HERE, 'src', 'products.json')
GATE_PASSWORD = os.environ.get('GATE_PASSWORD', 'mayorga2026')
CDN = 'https://mayorgacoffee.com/cdn/shop/files/'

def cyrb53(s, seed=0):
    M = 0xFFFFFFFF
    def imul(a, b): return (a * b) & M
    h1 = (0xdeadbeef ^ seed) & M; h2 = (0x41c6ce57 ^ seed) & M
    for ch in s:
        c = ord(ch)
        h1 = imul(h1 ^ c, 2654435761); h2 = imul(h2 ^ c, 1597334677)
    h1 = imul(h1 ^ (h1 >> 16), 2246822507) ^ imul(h2 ^ (h2 >> 13), 3266489909)
    h2 = imul(h2 ^ (h2 >> 16), 2246822507) ^ imul(h1 ^ (h1 >> 13), 3266489909)
    return 4294967296 * (2097151 & (h2 & M)) + (h1 & M)

def img(name, w=800):
    return f'{CDN}{name}?width={w}'

# ---------- product data (real, from /products.json) ----------
raw = {p['handle']: p for p in json.load(open(SRC, encoding='utf8'))['products']}
ROAST = {'cubanoroast':'Dark Roast','winterblend':'Dark Roast','muy-macho':'Very Dark Roast','buenosdias':'Light Roast',
 'elsalvador':'Medium Roast','decafcubano':'Dark Roast','artesano-blend':'Medium Roast','guatemala':'Medium Roast',
 'bolivia':'Light Roast','nicaragua':'Medium Roast','hondurascapucas':'Medium Roast','peru-amazonas':'Light Roast',
 'colombia-santamaria':'Medium Roast','decaf-honduras':'Medium Roast','dulce-de-leche':'Flavored'}
RATING = {'cubanoroast':(4.9,1277),'winterblend':(4.8,399),'muy-macho':(4.9,498),'buenosdias':(4.7,121),
 'elsalvador':(4.7,79),'decafcubano':(4.9,601),'912giftbox-ts':(4.9,1504),'artesano-blend':(4.8,860)}
ORDER = ['cubanoroast','winterblend','muy-macho','buenosdias','elsalvador','decafcubano','artesano-blend','guatemala',
 'bolivia','nicaragua','hondurascapucas','peru-amazonas','colombia-santamaria','decaf-honduras','dulce-de-leche',
 '912giftbox-ts','912giftbox-seas','912giftbox-so','signature-blends-subscription','single-origin-subscription']
PRODUCTS = []
for h in ORDER:
    p = raw.get(h)
    if not p: continue
    vs = p['variants']
    prices = sorted(float(v['price']) for v in vs)
    sizes = [o for o in p['options'] if o['name'] in ('Size', 'Title')]
    size_vals = sizes[0]['values'] if sizes and sizes[0]['values'] != ['Default Title'] else []
    size_price = {}
    for v in vs:
        k = v['option1']
        size_price.setdefault(k, float(v['price']))
    grinds = next((o['values'] for o in p['options'] if o['name'] == 'Grind'), [])
    body = re.sub(r'<meta[^>]*>', '', p['body_html'] or '')
    body = re.sub(r'<(?!/?(p|strong|b|br|ul|li)\b)[^>]+>', '', body)
    r = RATING.get(h, (4.8, 120 + (sum(map(ord, h)) % 400)))
    PRODUCTS.append(dict(
        h=h, t=p['title'].replace('�', 'í'), roast=ROAST.get(h, p['product_type'] or 'Coffee'),
        price=prices[0], from_=len(set(prices)) > 1, sizes=size_vals, sp=size_price, grinds=grinds,
        imgs=[i['src'].split('?')[0] + '?width=900' for i in p['images'][:8]],
        rating=r[0], reviews=r[1], body=body[:900], type=p['product_type']))
# nice display names for mojibake titles
FIX = {'buenosdias': 'Buenos Días', 'peru-amazonas': 'Perú Amazonas', 'colombia-santamaria': 'Colombia Santa María'}
for p in PRODUCTS:
    if p['h'] in FIX: p['t'] = FIX[p['h']]
    # start-from price shown on live site is the 12oz size
    if '12oz' in p['sp']: p['price'] = p['sp']['12oz']

NAV = [  # (label, href, [(sub label, href)])
 ('Shop', 'collection.html', [('All Coffee','collection.html'),('Signature Blends','collection.html?r=Dark'),('Single Origins','collection.html?r=Origin'),
   ('Decaf','collection.html?r=Decaf'),('Light Roast','collection.html?r=Light'),('Medium Roast','collection.html?r=Medium'),
   ('Dark Roast','collection.html?r=Dark'),('Very Dark Roast','collection.html?r=Very'),('Coffee Trios & Gifts','collection.html?r=Gift'),
   ('Chia Seeds & Beans','collection.html')]),
 ('Subscribe & Save', 'collection.html?r=Subscription', []),
 ('Orgullo Latino Blog', '#', []),
 ('About', '#', [('Our Napkin Story','#napkin'),('Our Purpose','#napkin'),('Mold & Mycotoxins Free','#'),('Contact','#')]),
]
MEGA_ORIGINS = [('Peru','peru-amazonas'),('Nicaragua','nicaragua'),('Honduras','hondurascapucas'),('El Salvador','elsalvador'),
                ('Colombia','colombia-santamaria'),('Bolivia','bolivia'),('Guatemala','guatemala')]
CATS = [('All Coffee','Every roast, one place','cubanoroast'),('Signature Blends','Our house favorites','muy-macho'),
 ('Single Origins','Farm-specific lots','guatemala'),('Decaf','Swiss-water, full flavor','decafcubano'),
 ('Light Roast','Bright & fruity','buenosdias'),('Medium Roast','Balanced & smooth','artesano-blend'),
 ('Dark Roast','Bold & sweet','cubanoroast'),('Very Dark Roast','Smoky & intense','muy-macho'),
 ('Gift Packs','Trios made to share','912giftbox-ts'),('Subscriptions','Save 10% every order','signature-blends-subscription')]
CATQ = {'All Coffee':'','Signature Blends':'Dark','Single Origins':'Origin','Decaf':'Decaf','Light Roast':'Light','Medium Roast':'Medium','Dark Roast':'Dark','Very Dark Roast':'Very','Gift Packs':'Gift','Subscriptions':'Subscription'}

HERO = [  # (img, eyebrow, title, copy, cta, href)
 ('Gift_Pack_Hero_Banner_1.png','GIFTING MADE EASY','GIVE THEM A COFFEE THEY’LL LOVE','Share the warmth of cafecito this holiday season with gift packs made for every kind of coffee lover on your list.','SHOP GIFT PACKS','collection.html?r=Gift'),
 ('Winter_Blend_7_Website-Banner_Oct2026.png','SEASONAL BLEND','WINTER BLEND IS BACK','Notes of dark chocolate, toasted nuts and a hint of spice. Limited run, organic, small-batch roasted.','SHOP WINTER BLEND','product.html?h=winterblend'),
 ('Subscription_Hero_Banner_Sep2026.png','SUBSCRIBE & SAVE','NEVER RUN OUT OF CAFECITO','Save 10% on every recurring order and skip or cancel anytime.','BUILD MY SUBSCRIPTION','collection.html?r=Subscription'),
 ('Fall_2_Website-Banner_Sep2026.png','FALL FAVORITES','COZY UP WITH A BOLD CUP','Rich dark roasts that taste like home.','SHOP DARK ROASTS','collection.html?r=Dark'),
 ('Jul2024_Website_Banner__Coffee_Drinking.png','ORGANIC · SPECIALTY GRADE','COFFEE WITH A PURPOSE','Grown by families we know. Roasted fresh in Miami.','SHOP ALL COFFEE','collection.html'),
]
TESTI = [  # (thumb, quote, product handle)
 ('d1af34713efb42f4aa1c05067f06085d.thumbnail.0000000000_360x.jpg','Who agrees? 😉','artesano-blend'),
 ('93d50b52b6234e7cb41a5545e74a2982.thumbnail.0000000000_360x.jpg','No regrets 😎','cubanoroast'),
 ('ce2ed45130bb4a01a5bb228b9d09e545.thumbnail.0000000000_360x.jpg','The days keep getting warmer, so the perfect iced coffee…','decafcubano'),
 ('f30626794f0343c396c67178f752aae2.thumbnail.0000000000_360x.jpg','It could be 150° outside and they are still…','muy-macho'),
 ('d1af34713efb42f4aa1c05067f06085d.thumbnail.0000000000_360x.jpg','Best café de olla recipe!','artesano-blend'),
]
def timg(n): return f'{CDN}preview_images/{n}'

CSS = r"""
:root{--yellow:#fbb130;--cream:#e2d8c2;--cream2:#ece3d3;--brown:#6e3728;--red:#a73439;--red-d:#8c282c;--ink:#6e3728;--muted:#8a6a5c;--line:#d3c6a9;--soft:#efe6d3;--maxw:1480px;--font:'Nunito Sans',system-ui,sans-serif;--head:'Londrina Solid','Impact',sans-serif;--barh:38px;--hh:60px}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--cream);color:var(--ink);font-family:var(--font);font-size:15px;line-height:1.5;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}img{max-width:100%;display:block}button{font:inherit;cursor:pointer}
h1,h2,h3,.head{font-family:var(--head);font-weight:900;letter-spacing:.01em;text-transform:uppercase;color:var(--brown);margin:0}
#viewport{container-type:inline-size;margin:0 auto;transition:max-width .25s;position:relative}
body.mobile #viewport{max-width:420px;box-shadow:0 0 0 1px #0002,0 10px 40px #0003}
#pbar{position:fixed;top:0;left:0;right:0;z-index:2000;background:#1c1c1c;color:#fff;height:var(--barh);display:flex;gap:6px;align-items:center;padding:0 12px;font-size:12px;overflow-x:auto;white-space:nowrap}
#pbar a,#pbar button{color:#fff;background:#ffffff1f;border:0;padding:5px 10px;border-radius:99px;font-size:12px}#pbar a.on,#pbar button.on{background:var(--yellow);color:#000}#pbar b{margin-right:8px;opacity:.7;font-weight:600}
body{padding-top:var(--barh);overflow-x:clip}footer .fg>*{min-width:0}
.ann{background:var(--brown);color:#fff;overflow:hidden;white-space:nowrap;font-size:12px;font-weight:700;height:34px;display:flex;align-items:center}
.ann .track{display:inline-flex;animation:mq 40s linear infinite}.ann span{padding:0 28px}.ann span:after{content:'•';margin-left:56px;opacity:.6}
@keyframes mq{to{transform:translateX(-50%)}}
header.site{position:sticky;top:var(--barh);z-index:900;background:var(--yellow);height:var(--hh)}
.hin{max-width:var(--maxw);margin:0 auto;height:100%;display:flex;align-items:center;padding:0 28px;gap:26px}
.logo{order:-1;display:flex;align-items:center}.logo img{height:36px;width:auto}
nav.main{display:flex;gap:4px;height:100%}nav.main>div{display:flex;align-items:center}
nav.main>div>a{padding:0 12px;font-weight:600;font-size:14px;height:100%;display:flex;align-items:center;gap:4px}
nav.main>div>a .car{font-size:9px}
.mega{position:absolute;left:0;right:0;top:100%;background:#fffaf0;border-top:1px solid #0001;box-shadow:0 18px 30px #0002;display:none;z-index:50}
nav.main>div:hover .mega,nav.main>div:focus-within .mega{display:block}
.megain{max-width:var(--maxw);margin:0 auto;padding:26px 28px;display:grid;grid-template-columns:1.1fr 1.5fr 1.2fr;gap:30px}
.megain h4{font-family:var(--head);font-size:20px;margin:0 0 10px;text-transform:uppercase}
.megain ul{list-style:none;margin:0;padding:0;columns:2}.megain li a{display:block;padding:4px 0;font-weight:600}.megain li a:hover{color:var(--red)}
.mtiles{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.mtile{text-align:center;font-size:13px;font-weight:700}
.mtile .c{width:84px;height:84px;border-radius:50%;margin:0 auto 6px;background:var(--cream) center/cover;border:3px solid #fff;box-shadow:0 2px 6px #0002}
.nav .links a.mega-chip,.chip{display:inline-block;padding:6px 12px;border:1px solid var(--line);border-radius:99px;font-size:12px;font-weight:700;margin:0 6px 6px 0;background:#fff}
.promo{background:var(--brown);color:#fff;border-radius:10px;padding:18px;display:flex;gap:12px;align-items:center}.promo img{width:90px}.promo h4{color:#fff;margin:0}
.hicons{margin-left:auto;display:flex;gap:6px;align-items:center}.ib{position:relative;background:none;border:0;width:38px;height:38px;display:grid;place-items:center;color:var(--brown);border-radius:50%}
.ib:hover{background:#0000000f}.ib svg{width:22px;height:22px;stroke:currentColor;fill:none;stroke-width:1.8}.cnt{position:absolute;top:2px;right:0;background:var(--brown);color:#fff;font-size:10px;min-width:16px;height:16px;border-radius:9px;display:grid;place-items:center;font-weight:800}
.burger{display:none}
.btn{display:inline-block;background:var(--red);color:#fff;border:0;border-radius:99px;padding:12px 24px;font-weight:800;text-transform:uppercase;letter-spacing:.03em;font-size:14px;text-align:center}.btn:hover{background:var(--red-d)}
.btn.ghost{background:transparent;color:var(--red);border:2px solid var(--red)}.btn.sm{padding:9px 18px;font-size:13px}.btn.block{display:block;width:100%}
.wrap{max-width:var(--maxw);margin:0 auto;padding:0 28px}
section{position:relative}.sec-h{text-align:center;font-size:44px;margin:60px 0 28px}
/* hero */
.hero{position:relative;overflow:hidden;background:#222}.hero .slides{display:flex;transition:transform .6s}.hero .sl{min-width:100%;position:relative;aspect-ratio:2.35/1;background:#333}
.hero .sl>img{width:100%;height:100%;object-fit:cover}.hero .txt{position:absolute;left:4%;top:50%;transform:translateY(-50%);max-width:34%;color:#fff}
.hero .txt small{font-weight:800;letter-spacing:.06em;font-size:12px}.hero .txt h2{color:#fff;font-size:clamp(30px,4vw,62px);line-height:1;margin:10px 0}.hero .txt p{font-size:15px;margin:0 0 18px}
.dots{display:flex;gap:8px;justify-content:center;position:absolute;bottom:34px;left:0;right:0}.dots i{width:8px;height:8px;border-radius:50%;background:#fff8;cursor:pointer}.dots i.on{width:26px;border-radius:5px;background:var(--red)}
.hero:after{content:'';position:absolute;left:0;right:0;bottom:-1px;height:22px;background:var(--cream);clip-path:polygon(0 100%,2% 20%,5% 70%,8% 30%,12% 75%,16% 25%,20% 65%,25% 30%,30% 80%,35% 25%,40% 70%,45% 30%,50% 75%,55% 25%,60% 70%,65% 30%,70% 80%,75% 25%,80% 70%,85% 30%,90% 75%,95% 20%,100% 70%,100% 100%)}
/* cards */
.rail{display:grid;grid-auto-flow:column;grid-auto-columns:calc((100% - 72px)/4);gap:24px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;padding-bottom:6px}
.rail::-webkit-scrollbar{display:none}.rail>*{scroll-snap-align:start}
.card{text-align:center;position:relative}.card .ph{background:#d9ceb5;aspect-ratio:1/1;position:relative;overflow:hidden;display:block}
.card .ph img{width:100%;height:100%;object-fit:contain;transition:transform .3s}.card:hover .ph img{transform:scale(1.04)}
.card h3{font-size:22px;margin:14px 0 2px;text-transform:none;font-family:var(--font);font-weight:800}.card .sub{color:var(--muted);font-size:14px}
.stars{color:#f5a623;letter-spacing:1px;font-size:14px}.rt{font-size:13px;font-weight:700}.price{font-weight:700;margin:2px 0 10px}
.heart{position:absolute;top:10px;left:10px;background:none;border:0;color:var(--red);font-size:22px;z-index:2;line-height:1;width:30px;height:30px}
.badge{position:absolute;top:10px;right:10px;background:var(--red);color:#fff;font-size:11px;font-weight:800;padding:3px 9px;border-radius:99px;z-index:2}
.swatches{display:flex;gap:6px;justify-content:center;margin:8px 0}.swatches i{width:22px;height:22px;border-radius:50%;background:#ccc center/cover;border:2px solid #fff;box-shadow:0 0 0 1px var(--line)}
.rdots{display:flex;gap:6px;justify-content:center;margin:22px 0}.rdots i{width:8px;height:8px;border-radius:50%;background:var(--red);opacity:.4}.rdots i.on{width:28px;border-radius:5px;opacity:1}
/* new arrivals */
.na{background:var(--cream2);border-radius:6px;display:grid;grid-template-columns:repeat(3,1fr);padding:30px 20px;gap:20px;text-align:center}
.na .c{width:min(150px,60%);aspect-ratio:1;border-radius:50%;background:#c9bb98;margin:0 auto 14px;display:grid;place-items:center;overflow:hidden}.na .c img{width:90%}.na h3{font-size:22px;font-family:var(--font);text-transform:none;font-weight:800}
.pattern{height:34px;background:repeat-x center/auto 100%;margin:46px 0}
.split{display:grid;grid-template-columns:1fr 1fr;align-items:center;gap:0}.split .t{padding:40px 5%}.split h2{font-size:38px;margin-bottom:12px}.split p{margin:0 0 14px}
.split.rev .im{order:2}.split .im img{width:100%;height:100%;object-fit:cover;max-height:560px}
.vid{position:relative;cursor:pointer;background:#933;overflow:hidden}.vid:after{content:'▶';position:absolute;inset:0;display:grid;place-items:center;color:#fff;font-size:40px;text-shadow:0 2px 12px #0006}
.napkin{background:var(--cream2);margin-top:50px}.napkin .sig{height:50px;width:auto;margin:6px 0 12px}
/* shoppable */
.shop-rail{display:grid;grid-auto-flow:column;grid-auto-columns:calc((100% - 80px)/5);gap:20px;overflow-x:auto;scrollbar-width:none;padding:0 4px}.shop-rail::-webkit-scrollbar{display:none}
.rv{background:#ece3d3;border:1px solid var(--line);border-radius:8px;padding:6px;font-size:13px}.rv .v{aspect-ratio:9/16;background:#222 center/cover;border-radius:6px;position:relative;cursor:pointer}
.rv .v:after{content:'▶';position:absolute;right:10px;bottom:10px;color:#fff;background:#0007;border-radius:50%;width:28px;height:28px;display:grid;place-items:center;font-size:11px}
.rv q{display:block;padding:8px 4px 4px;font-weight:600;quotes:none;min-height:42px}.rv .mini{display:flex;align-items:center;gap:8px;background:#fff;border-radius:8px;padding:6px 8px}.rv .mini img{width:34px;height:42px;object-fit:contain}.rv .mini b{font-size:12px;display:block}.rv .mini .btn{margin-left:auto;padding:7px 14px;font-size:12px}
.sbtn{position:absolute;top:50%;z-index:3;width:40px;height:40px;border-radius:50%;background:#fff;border:1px solid var(--line);box-shadow:0 2px 8px #0002;font-size:18px;transform:translateY(-50%)}
/* footer */
footer{background:var(--brown);color:#f3e9d6;margin-top:70px;padding:50px 0 30px}footer .fg{display:grid;grid-template-columns:1.4fr 1fr 1fr 1.4fr;gap:30px}footer h4{font-family:var(--head);font-size:22px;color:#fff;margin:0 0 10px;text-transform:uppercase}
footer a{display:block;padding:3px 0;color:#f3e9d6}footer a:hover{color:var(--yellow)}.nl{display:flex;gap:6px}.nl input{flex:1;min-width:0;width:100%;padding:12px 14px;border-radius:99px;border:0;font:inherit}.copy{border-top:1px solid #fff3;margin-top:30px;padding-top:18px;font-size:13px;opacity:.8;display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px}
/* overlays */
.ov{position:fixed;inset:0;background:#0008;z-index:3000;display:none}.ov.open{display:block}
.drawer{position:fixed;top:0;right:0;bottom:0;width:min(440px,100%);background:#fffaf0;z-index:3001;transform:translateX(100%);transition:transform .3s;display:flex;flex-direction:column}.drawer.open{transform:none}
.dh{display:flex;justify-content:space-between;align-items:center;padding:16px 20px;border-bottom:1px solid var(--line)}.dh h3{font-size:26px}.x{background:none;border:0;font-size:28px;line-height:1;color:var(--brown)}
.cbody{flex:1;overflow:auto;padding:14px 20px}.free{background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 14px;font-size:13px;font-weight:700;margin-bottom:14px}.bar{height:8px;background:#eadfc8;border-radius:5px;margin-top:6px;overflow:hidden}.bar i{display:block;height:100%;background:var(--red);transition:width .3s}
.ci{display:grid;grid-template-columns:78px 1fr auto;gap:12px;padding:12px 0;border-bottom:1px solid var(--line)}.ci img{width:78px;height:92px;object-fit:contain;background:#d9ceb5;border-radius:6px}.ci b{display:block}.ci small{color:var(--muted)}
.qty{display:inline-flex;border:1px solid var(--line);border-radius:99px;margin-top:6px;background:#fff}.qty button{background:none;border:0;width:28px;height:28px;font-size:16px}.qty span{width:26px;text-align:center;line-height:28px;font-weight:700}
.lnk{background:none;border:0;color:var(--red);text-decoration:underline;font-size:12px;padding:0 8px 0 0}
.csticky{border-top:1px solid var(--line);padding:14px 20px;background:#fffaf0}.coupon{display:flex;gap:6px;margin-bottom:10px}.coupon input{flex:1;padding:10px 14px;border:1px solid var(--line);border-radius:99px;font:inherit}
.rail.small{grid-auto-columns:130px;gap:10px}.rail.small .card h3{font-size:13px;margin:6px 0 0}
.modal{position:fixed;left:50%;top:50%;transform:translate(-50%,-48%);width:min(860px,94%);max-height:92vh;overflow:auto;background:#fffaf0;border-radius:14px;z-index:3101;display:none;box-shadow:0 20px 60px #0005}.modal.open{display:block}
.qm{display:grid;grid-template-columns:1fr 1fr}.qm .im{background:#d9ceb5;display:grid;place-items:center;padding:20px}.qm .im img{max-height:420px;object-fit:contain}.qm .in{padding:28px}.qm h3{font-size:34px}
.opt{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 16px}.opt button{border:1.5px solid var(--line);background:#fff;border-radius:99px;padding:8px 16px;font-weight:700;color:var(--brown)}.opt button.on{border-color:var(--red);background:var(--red);color:#fff}
.lbl{font-weight:800;font-size:13px;text-transform:uppercase;letter-spacing:.04em}
.search{position:fixed;inset:0;background:#fffaf0;z-index:3200;display:none;overflow:auto}.search.open{display:block}.search .si{max-width:900px;margin:60px auto;padding:0 24px}.search input{width:100%;font:inherit;font-size:22px;padding:16px 22px;border:2px solid var(--brown);border-radius:99px;background:#fff;color:var(--brown)}
.toast{position:fixed;left:50%;bottom:30px;transform:translateX(-50%);background:var(--brown);color:#fff;padding:12px 22px;border-radius:99px;z-index:4000;font-weight:700;display:none}
.rbp{position:fixed;left:14px;bottom:14px;z-index:1500;background:#fff;border-radius:10px;box-shadow:0 6px 24px #0003;padding:10px 14px;display:flex;gap:10px;align-items:center;font-size:12px;max-width:290px;transition:.4s;transform:translateY(130%)}.rbp.show{transform:none}.rbp img{width:44px;height:52px;object-fit:contain}
/* mobile drawer */
.mdr{position:fixed;top:0;left:0;bottom:0;width:min(380px,92%);background:#fffaf0;z-index:3001;transform:translateX(-100%);transition:transform .3s;overflow:hidden}.mdr.open{transform:none}
.mdr .pane{position:absolute;inset:0;overflow:auto;background:#fffaf0;transition:transform .3s;padding-bottom:30px}.mdr .pane.sub{transform:translateX(100%)}.mdr .pane.sub.in{transform:none}.mdr .pane.root.out{transform:translateX(-30%)}
.mdr .row{display:flex;justify-content:space-between;align-items:center;padding:16px 22px;border-bottom:1px solid var(--line);font-weight:700;font-size:16px;width:100%;background:none;border-left:0;border-right:0;border-top:0;color:var(--brown);text-align:left}
.mdr .back{padding:16px 22px;font-weight:800;background:var(--soft);border:0;width:100%;text-align:left;color:var(--brown)}
/* PLP */
.crumb{font-size:13px;color:var(--muted);padding:16px 0}.plp-h{font-size:56px;margin:6px 0 6px}.strip{position:relative;overflow:hidden;margin:20px 0 10px}.strip .tr{display:flex;gap:14px;overflow-x:auto;scrollbar-width:none}.strip .tr::-webkit-scrollbar{display:none}
.ctile{flex:0 0 190px;background:#fffaf0;border:1px solid var(--line);border-radius:10px;overflow:hidden;text-align:left}.ctile .i{aspect-ratio:1.3;background:#d9ceb5}.ctile .i img{width:100%;height:100%;object-fit:contain}.ctile div.t{padding:8px 12px}.ctile b{display:block}.ctile small{color:var(--muted)}
.tool{display:flex;gap:10px;align-items:center;flex-wrap:wrap;padding:14px 0;border-bottom:1px solid var(--line);margin-bottom:22px}.tool select{padding:9px 14px;border-radius:99px;border:1px solid var(--line);background:#fff;font:inherit;color:var(--brown)}.tool .sp{flex:1}
.chip.on{background:var(--brown);color:#fff;border-color:var(--brown)}.chip{cursor:pointer;margin:0}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:28px 24px}.fbtn{display:none}
.sheet{position:fixed;left:0;right:0;bottom:0;background:#fffaf0;z-index:3101;border-radius:18px 18px 0 0;padding:20px;transform:translateY(100%);transition:.3s;max-height:80vh;overflow:auto}.sheet.open{transform:none}
/* PDP */
.pdp{display:grid;grid-template-columns:1.1fr 1fr;gap:50px;padding:10px 0 40px}.gal{display:grid;grid-template-columns:80px 1fr;gap:14px;align-items:start}.thumbs{display:flex;flex-direction:column;gap:10px;overflow:auto;scrollbar-width:thin}.thumbs img{width:80px;height:80px;object-fit:contain;background:#d9ceb5;border:2px solid transparent;border-radius:6px;cursor:pointer}.thumbs img.on{border-color:var(--red)}
.mainimg{position:relative;background:#d9ceb5;border-radius:8px}.mainimg>img{width:100%;aspect-ratio:1;object-fit:contain}
.sring{position:absolute;bottom:14px;left:14px;width:56px;height:56px;border-radius:50%;background:var(--red) center/cover;border:3px solid #fff;color:#fff;display:grid;place-items:center;z-index:3;animation:pulse 1.8s infinite}
@keyframes pulse{0%{box-shadow:0 0 0 0 #a7343988}70%{box-shadow:0 0 0 16px #a7343900}100%{box-shadow:0 0 0 0 #a7343900}}
.pdp h1{font-size:54px;line-height:1}.pdp .price2{font-size:24px;font-weight:800;margin:10px 0}.sticky-pdp{position:sticky;top:calc(var(--barh) + var(--hh) + 20px);align-self:start}
.sub-opt{border:2px solid var(--line);border-radius:10px;padding:12px 14px;margin:8px 0;display:flex;gap:10px;align-items:center;cursor:pointer;background:#fff}.sub-opt.on{border-color:var(--red);background:#fff4ee}
.psub{position:sticky;top:calc(var(--barh) + var(--hh));background:#fffaf0;z-index:800;border-bottom:1px solid var(--line);display:none}.psub.show{display:block}.psub .in{max-width:var(--maxw);margin:0 auto;display:flex;gap:6px;overflow-x:auto;padding:0 28px;scrollbar-width:none}.psub a{padding:14px 18px;font-weight:800;white-space:nowrap;border-bottom:3px solid transparent}.psub a.on{border-color:var(--red);color:var(--red)}
.psec{padding:50px 0;scroll-margin-top:130px}.psec h2{font-size:38px;margin-bottom:16px}
.acc details{border-bottom:1px solid var(--line);padding:14px 0}.acc summary{font-weight:800;cursor:pointer}
.sat{position:fixed;left:0;right:0;bottom:0;background:#fffaf0;border-top:1px solid var(--line);z-index:1400;padding:10px 28px;transform:translateY(110%);transition:.3s;display:flex;align-items:center;gap:14px}.sat.show{transform:none}.sat img{width:48px;height:56px;object-fit:contain;background:#d9ceb5;border-radius:6px}.sat .btn{margin-left:auto}
.story{position:fixed;inset:0;background:#000d;z-index:3300;display:none;align-items:center;justify-content:center}.story.open{display:flex}
.sc{width:min(400px,100%);height:min(780px,96vh);background:#111 center/cover;border-radius:18px;position:relative;overflow:hidden;color:#fff;display:flex;flex-direction:column;justify-content:flex-end}
.sbars{position:absolute;top:10px;left:10px;right:10px;display:flex;gap:4px;z-index:3}.sbars i{flex:1;height:3px;background:#fff5;border-radius:2px;overflow:hidden}.sbars i b{display:block;height:100%;width:0;background:#fff}
.sc .nv{position:absolute;top:0;bottom:90px;width:40%;z-index:2}.sc .nv.p{left:0}.sc .nv.n{right:0}.sc .cap{padding:0 18px 12px;z-index:3;text-shadow:0 1px 6px #000a;font-weight:700}
.sc .sb{background:#fffaf0;color:var(--brown);padding:10px 12px;display:flex;gap:8px;align-items:center;z-index:3}.sc .sb img{width:42px;height:50px;object-fit:contain}.sc .sb b{font-size:13px;flex:1}.sc .sb .btn{padding:8px 12px;font-size:11px}
.sx{position:absolute;top:22px;right:14px;z-index:4;color:#fff;background:none;border:0;font-size:28px}
.gate{position:fixed;inset:0;z-index:9999;background:var(--yellow);display:none;place-items:center;text-align:center;padding:20px}body.locked .gate{display:grid}body.locked{overflow:hidden}
.gate .bx{background:#fffaf0;border-radius:18px;padding:36px;max-width:380px;width:100%}.gate img{height:48px;margin:0 auto 14px}.gate input{width:100%;padding:13px 18px;border-radius:99px;border:2px solid var(--brown);font:inherit;margin:14px 0;text-align:center}.gate p.er{color:var(--red);font-size:13px;min-height:18px;margin:0}
.hub{max-width:900px;margin:40px auto;padding:0 24px}.hub a.tile{display:block;background:#fffaf0;border:1px solid var(--line);border-radius:12px;padding:18px 22px;margin:12px 0;font-weight:800}
.hub a.tile small{display:block;font-weight:500;color:var(--muted)}
@container (max-width:900px),(max-width:760px){}
@media(max-width:1100px){.grid{grid-template-columns:repeat(3,1fr)}.rail{grid-auto-columns:calc((100% - 24px)/2)}.shop-rail{grid-auto-columns:calc((100% - 40px)/3)}.megain{grid-template-columns:1fr 1fr}}
@media(max-width:760px){
 :root{--hh:56px}nav.main{display:none}.burger{display:grid}.hin{padding:0 12px;gap:4px}.logo{position:absolute;left:50%;transform:translateX(-50%);order:0}.hicons .hide-m{display:none}
 .wrap{padding:0 16px}.sec-h{font-size:32px;margin:40px 0 18px}.hero .sl{aspect-ratio:auto;min-height:420px}.hero .sl>img{position:absolute;inset:0}.hero .txt{max-width:88%;top:auto;bottom:70px;transform:none}.hero .txt h2{font-size:34px}
 .rail{grid-auto-columns:78%}.shop-rail{grid-auto-columns:70%}.na{grid-template-columns:1fr}.split{grid-template-columns:1fr}.split.rev .im{order:0}.split .t{padding:26px 16px}
 .grid{grid-template-columns:repeat(2,1fr);gap:20px 12px}.card h3{font-size:16px}.plp-h{font-size:38px}.pdp{grid-template-columns:1fr;gap:20px}.gal{grid-template-columns:1fr}.thumbs{flex-direction:row;order:2}.pdp h1{font-size:40px}
 footer .fg{grid-template-columns:1fr}.sbtn{display:none}.qm{grid-template-columns:1fr}.fbtn{display:inline-block}.tool .chips{display:none}.sc{border-radius:0;width:100vw;height:100vh;max-height:100vh}.story .sc{animation:up .3s}@keyframes up{from{transform:translateY(100%)}}
 .sat{padding:8px 12px}.sat .meta{display:none}.sticky-pdp{position:static}
}
body.mobile .hide-m,body.mobile nav.main{display:none}
"""

# mirror the phone layout into a container query so the toolbar Mobile toggle works on desktop
_i = CSS.index('@media(max-width:760px){') + len('@media(max-width:760px){')
_m = CSS[_i:CSS.rindex('}')]
CSS += '\n@container (max-width:760px){' + _m.replace(':root{--hh:56px}', '#viewport{--hh:56px}') + '}'
CSS += '\nbody.mobile .qm{grid-template-columns:1fr}body.mobile .sc{width:100vw;height:100vh;max-height:100vh;border-radius:0}body.mobile .sat .meta{display:none}\n'

def icon(n):
    d = {'search': '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>', 'user': '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-5 15-5 16 0"/>',
         'heart': '<path d="M12 21s-8-5.5-8-11a4.5 4.5 0 018-2.5A4.5 4.5 0 0120 10c0 5.500-8 11-8 11z"/>', 'bag': '<path d="M5 8h14l-1 13H6z"/><path d="M9 8a3 3 0 016 0"/>',
         'menu': '<path d="M3 6h18M3 12h18M3 18h18"/>'}[n]
    return f'<svg viewBox="0 0 24 24">{d}</svg>'

def header():
    nav = ''
    for lab, href, subs in NAV:
        mega = ''
        if lab == 'Shop':
            origins = ''.join(f'<a class="mtile" href="product.html?h={h}"><div class="c" style="background-image:url({next(p for p in PRODUCTS if p["h"]==h)["imgs"][0]})"></div>{n}</a>' for n, h in MEGA_ORIGINS[:4])
            mega = ('<div class="mega"><div class="megain"><div><h4>Shop Coffee</h4><ul>' + ''.join(f'<li><a href="{u}">{l}</a></li>' for l, u in subs) +
                    '</ul></div><div><h4>Shop by Origin</h4><div class="mtiles">' + origins + '</div><div style="margin-top:14px">' +
                    ''.join(f'<a class="chip" href="product.html?h={h}">{n}</a>' for n, h in MEGA_ORIGINS[4:]) + '<a class="chip" href="collection.html?r=Origin">All origins →</a></div></div>'
                    f'<div class="promo"><img src="{img("Gift_Pack_Hero_Banner_1.png",300)}" style="border-radius:8px;width:120px;height:90px;object-fit:cover"><div><h4>Gifting made easy</h4><p style="margin:2px 0 8px;font-size:13px">Trios & gift packs from $49.99</p><a class="btn sm" href="collection.html?r=Gift">Shop gifts</a></div></div></div></div>')
        elif subs:
            mega = '<div class="mega"><div class="megain" style="grid-template-columns:1fr"><ul style="columns:4">' + ''.join(f'<li><a href="{u}">{l}</a></li>' for l, u in subs) + '</ul></div></div>'
        car = '<span class="car">▾</span>' if subs else ''
        nav += f'<div><a href="{href}">{lab}{car}</a>{mega}</div>'
    return f'''<div class="ann"><div class="track">{''.join('<span>Subscribe now &amp; Save 10% on each order!</span><span>Free Shipping on all orders over $45!</span>' for _ in range(8))}</div></div>
<header class="site"><div class="hin"><button class="ib burger" data-act="menu" aria-label="Menu">{icon('menu')}</button>
<a class="logo" href="home.html"><img src="{CDN}mayorga-logo.svg" alt="Mayorga Coffee"></a>
<nav class="main">{nav}</nav>
<div class="hicons"><button class="ib" data-act="search" aria-label="Search">{icon('search')}</button><a class="ib hide-m" href="#" aria-label="Account">{icon('user')}</a>
<a class="ib" href="wishlist.html" aria-label="Wishlist">{icon('heart')}<span class="cnt" id="wcnt">0</span></a>
<button class="ib" data-act="cart" aria-label="Cart">{icon('bag')}<span class="cnt" id="ccnt">0</span></button></div></div></header>'''

def footer():
    return f'''<footer><div class="wrap"><div class="fg"><div><img src="{CDN}mayorga-logo.svg" style="height:40px;filter:brightness(0) invert(1);margin-bottom:12px"><p style="max-width:300px">Organic, specialty-grade coffee grown by families we know and roasted fresh in Miami.</p><h4 style="font-size:18px;margin-top:18px">Contact us</h4><a href="#">info@mayorgacoffee.com</a></div>
<div><h4>Browse</h4><a href="collection.html">Shop</a><a href="collection.html?r=Subscription">Subscriptions</a><a href="#">About</a><a href="#">Blog</a><a href="#">Contact</a><a href="#">Careers</a></div>
<div><h4>Info</h4><a href="#">Privacy Policy</a><a href="#">Terms of Service</a><a href="#">Loyalty Policy</a><a href="#">Shipping Policy</a><a href="#">Return Policy</a><a href="#">Cookies Policy</a></div>
<div><h4>Sign up for our newsletter</h4><div class="nl"><input placeholder="Email"><button class="btn sm">Join</button></div><p style="margin-top:16px">Facebook · Instagram · YouTube · TikTok</p></div></div>
<div class="copy"><span>© 2026, Mayorga Coffee</span><span>Visa · Mastercard · Amex · PayPal · Apple Pay</span></div></div></footer>'''

OVERLAYS = '''<div class="ov" id="ov"></div>
<aside class="drawer" id="cart" aria-label="Cart"><div class="dh"><h3>Your Cart</h3><button class="x" data-act="close">×</button></div><div class="cbody" id="cbody"></div><div class="csticky" id="cfoot"></div></aside>
<aside class="mdr" id="mdr"></aside>
<div class="modal" id="qm"></div>
<div class="search" id="search"><div class="si"><div style="text-align:right"><button class="x" data-act="close">×</button></div><input id="sq" placeholder="Search coffee, roasts, gifts…" autocomplete="off"><div id="sres"></div></div></div>
<div class="sheet" id="sheet"></div>
<div class="story" id="story"></div>
<div class="toast" id="toast"></div><div class="rbp" id="rbp"></div>'''

def gate_html():
    return f'<div class="gate"><div class="bx"><img src="{CDN}mayorga-logo.svg" alt=""><h3 style="font-size:28px">Private preview</h3><p style="margin:6px 0 0;color:#8a6a5c">Enter the password to view this mockup.</p><input id="gpw" type="password" placeholder="Password" autocomplete="off"><p class="er" id="ger"></p><button class="btn block" id="gbtn">Enter</button></div></div>'

def toolbar(active):
    links = [('index.html', 'Hub'), ('home.html', 'Home'), ('collection.html', 'Collection'), ('product.html?h=cubanoroast', 'Product'), ('wishlist.html', 'Wishlist')]
    return '<div id="pbar"><b>Mayorga mockup</b>' + ''.join(f'<a href="{u}" class="{"on" if u.split("?")[0]==active else ""}">{l}</a>' for u, l in links) + '<span style="flex:1"></span><button id="vd" class="on">Desktop</button><button id="vm">Mobile</button></div>'

def page(title, body, active, extra=''):
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Londrina+Solid:wght@400;900&family=Nunito+Sans:wght@400;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css"></head><body class="locked">{gate_html()}{toolbar(active)}<div id="viewport">{header()}<main>{body}</main>{footer()}</div>{OVERLAYS}
<script>window.PRODUCTS={json.dumps(PRODUCTS, ensure_ascii=False)};window.CATS={json.dumps(CATS)};window.CATQ={json.dumps(CATQ)};window.GATE={cyrb53(GATE_PASSWORD)};window.NAVSUBS={json.dumps(NAV)};window.TESTI={json.dumps(TESTI)};</script>
<script src="app.js"></script>{extra}</body></html>'''

def card_html(p):  # static server-side card; JS also renders same markup
    return ''

# ---------------- pages ----------------
home_body = f'''
<section class="hero" id="hero"><div class="slides">{''.join(f'<div class="sl"><img src="{img(i,1800)}" alt=""><div class="txt"><small>{e}</small><h2>{t}</h2><p>{c}</p><a class="btn" href="{u}">{cta}</a></div></div>' for i,e,t,c,cta,u in HERO)}</div><div class="dots">{''.join('<i></i>' for _ in HERO)}</div></section>
<section class="wrap"><h2 class="sec-h">Best Sellers</h2><div class="rail" id="best" data-list="cubanoroast,winterblend,muy-macho,buenosdias,artesano-blend,elsalvador,decafcubano,912giftbox-ts"></div><div class="rdots" id="bestdots"></div></section>
<section class="wrap"><h2 class="sec-h" style="margin-top:30px">New Arrivals</h2><div class="na">{''.join(f'<a href="collection.html?r=Gift"><div class="c"><img src="{img(f,500)}" alt=""></div><h3>{t}</h3></a>' for f,t in [("TopSellers_1_Nov2026.png","Top Sellers Gift Pack"),("Seasonal_1_Nov2026.png","Seasonal Gift Pack"),("SingleOrigins_1_Nov2026.png","Single Origins Gift Pack")])}</div></section>
<div class="pattern" style="background-image:url({img('pattern.png',400)})"></div>
<section class="wrap split" style="padding:0 28px"><div class="im"><img src="{img('Napkin_CTA_Image.webp',1200)}" alt=""></div><div class="t"><h2>Build your coffee subscription</h2><p>Smooth, bright, bold — or somewhere in between — We’ve got the roast to match your mood. <b>Enjoy 10%</b> off all recurring subscription orders</p><a class="btn" href="collection.html?r=Subscription">Subscribe &amp; Save 10%</a></div></section>
<section class="wrap"><h2 class="sec-h">Recently Viewed</h2><div class="rail" id="recent" data-list="elsalvador,decafcubano,muy-macho,912giftbox-ts"></div></section>
<section class="wrap" style="position:relative"><h2 class="sec-h">See What's Brewing</h2><button class="sbtn" style="left:-8px" data-scroll="-1">‹</button><button class="sbtn" style="right:-8px" data-scroll="1">›</button><div class="shop-rail" id="brew"></div></section>
<section class="wrap split rev" style="margin-top:60px;padding:0 28px"><div class="im"><img src="{img('BienvenidoTrio.jpg',1200)}" alt=""></div><div class="t"><h2>Gifts for coffee lovers</h2><p>Gifting our coffee means more than great flavor - it supports real farmers and their futures.</p><p>Explore our top coffee gifts: flavorful roasts, curated gift packs, and easy-to-send coffee subscriptions</p><a class="btn" href="collection.html?r=Gift">Shop coffee gifts</a></div></section>
<section class="napkin" id="napkin"><div class="split"><div class="vid im" id="napv"><img src="{img('Napkin_Video_Martin_and_Farmer_Thumbnail.png',1400)}" alt="" style="width:100%;height:100%;object-fit:cover"></div><div class="t" style="padding:40px 8%"><h2 style="font-size:30px">It all started with a napkin</h2><p>Most companies start with a business plan. Ours started with a napkin sketch from a farmer in Nicaragua who couldn't make money from his own coffee. Thirty years later, that's still the whole point.</p><img class="sig" src="{img('Martin_s_Signature_Name_Founder_CEO.png',500)}" alt="Martin Mayorga, Founder & CEO"><br><a class="btn" href="#">Our story</a></div></div></section>
<section class="wrap" style="text-align:center"><h2 class="sec-h">Our Specialty Coffee</h2><p style="max-width:720px;margin:-10px auto 26px">These beans come from land and people we know personally. This is organic coffee you can feel good about.</p><div class="rail" id="spec" style="text-align:left" data-list="guatemala,bolivia,nicaragua,hondurascapucas,peru-amazonas,colombia-santamaria"></div></section>'''

hub = f'''<div class="hub"><h1 style="font-size:60px">Mayorga Coffee</h1><p>Interactive mockup — design from the live site plus the features of the <b>“Mayorga Coffee Events” draft theme</b>.</p>
<a class="tile" href="home.html">Home<small>Hero slideshow · Best sellers · Shoppable “See what’s brewing” reels · Subscription · Gifts · Napkin story</small></a>
<a class="tile" href="collection.html">Collection (PLP)<small>Looping category strip · filters · sort · swatches · mobile sheets</small></a>
<a class="tile" href="product.html?h=cubanoroast">Product (PDP)<small>Gallery · subscribe &amp; save · sticky ATC · Stories · section sub-nav</small></a>
<a class="tile" href="wishlist.html">Wishlist<small>Saved items (localStorage)</small></a>
<p style="font-size:13px;color:#8a6a5c">Cart opens as a mini-cart drawer from every cart icon. Use the toolbar to toggle Mobile.</p></div>'''
coll_body = '''<div class="wrap"><div class="crumb"><a href="home.html">Home</a> / <span id="cname">All Coffee</span></div><h1 class="plp-h" id="ctitle">All Coffee</h1>
<div class="strip"><button class="sbtn" style="right:4px;z-index:5" data-strip="1">›</button><div class="tr" id="cstrip"></div></div>
<div class="tool"><button class="btn ghost sm fbtn" data-act="filter">Filter</button><div class="chips" id="chips"></div><span class="sp"></span><span id="ccount" style="color:#8a6a5c"></span><select id="sort"><option value="feat">Featured</option><option value="pa">Price: low to high</option><option value="pd">Price: high to low</option><option value="rt">Top rated</option></select></div>
<div id="achips" style="margin-bottom:12px"></div><div class="grid" id="grid"></div></div>'''
pdp_body = '''<div class="psub" id="psub"><div class="in" id="psubin"></div></div><div class="wrap"><div class="crumb"><a href="home.html">Home</a> / <a href="collection.html">Coffee</a> / <span id="pcrumb"></span></div><div id="pdp"></div>
<section class="psec" id="sec-details"></section><section class="psec" id="sec-faq"></section><section class="psec" id="sec-reviews"></section><section class="psec" id="sec-like"><h2>You May Like</h2><div class="rail" id="like"></div></section></div><div class="sat" id="sat"></div>'''
wish_body = '<div class="wrap"><div class="crumb"><a href="home.html">Home</a> / Wishlist</div><h1 class="plp-h">My Wishlist</h1><div class="grid" id="wgrid" style="margin-bottom:60px"></div></div>'

JS = open(os.path.join(HERE, 'app.js'), encoding='utf8').read()

def build():
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    pages = {
     'index.html': page('Mayorga Coffee — Mockup', hub, 'index.html'),
     'home.html': page('Mayorga Coffee | Organic Specialty Coffee', home_body, 'home.html', '<script>initHome()</script>'),
     'collection.html': page('All Coffee — Mayorga Coffee', coll_body, 'collection.html', '<script>initPLP()</script>'),
     'product.html': page('Product — Mayorga Coffee', pdp_body, 'product.html', '<script>initPDP()</script>'),
     'wishlist.html': page('Wishlist — Mayorga Coffee', wish_body, 'wishlist.html', '<script>initWish()</script>'),
     'cart.html': '<!DOCTYPE html><meta http-equiv="refresh" content="0;url=home.html"><script>location.replace("home.html#cart")</script>',
    }
    for n, h in pages.items(): open(os.path.join(OUT, n), 'w', encoding='utf8').write(h)
    open(os.path.join(OUT, 'style.css'), 'w', encoding='utf8').write(CSS)
    open(os.path.join(OUT, 'app.js'), 'w', encoding='utf8').write(JS)
    localise()

def localise():
    """download every remote image/font-less asset to assets/ and rewrite refs"""
    os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
    files = [os.path.join(OUT, f) for f in os.listdir(OUT) if f.endswith(('.html', '.css', '.js'))]
    pat = re.compile(r'https://(?:mayorgacoffee\.com/cdn/shop|cdn\.shopify\.com/s/files)/[^\s"\'()<>\\,]+?\.(?:png|jpg|jpeg|webp|svg|gif)(?:\?[^\s"\'()<>\\,]*)?', re.I)
    urls = set()
    for f in files: urls |= set(pat.findall(open(f, encoding='utf8').read()))
    def fetch(u):
        ext = re.search(r'\.(png|jpe?g|webp|svg|gif)', u.split('?')[0], re.I).group(1).lower()
        name = hashlib.md5(u.encode()).hexdigest()[:14] + '.' + ext
        dest = os.path.join(OUT, 'assets', name)
        if not os.path.exists(dest):
            try:
                req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
                open(dest, 'wb').write(urllib.request.urlopen(req, timeout=40).read())
            except Exception as e:
                print('FAIL', u, e); return u, None
        return u, 'assets/' + name
    with concurrent.futures.ThreadPoolExecutor(12) as ex: m = dict(ex.map(fetch, sorted(urls)))
    for f in files:
        s = open(f, encoding='utf8').read()
        for u in sorted(m, key=len, reverse=True):
            if m[u]: s = s.replace(u, m[u])
        open(f, 'w', encoding='utf8').write(s)
    print('localised', sum(1 for v in m.values() if v), '/', len(m))

if __name__ == '__main__':
    build()
