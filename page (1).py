import glob, json, os, datetime as dt
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw

video = os.path.basename(sorted(glob.glob('site/*.mp4'))[-1])
now = dt.datetime.now(ZoneInfo('Africa/Tunis')).strftime('%d/%m %H:%M')
pages = [open(p, encoding='utf-8').read() for p in glob.glob('office*.html')]
page = max(pages, key=lambda s: ("'Telegram'" in s, "id:'boss'" in s, len(s)))

# icone de l'application
for n in (192, 512):
    im = Image.new('RGB', (n, n), (16, 26, 34))
    g = ImageDraw.Draw(im)
    g.ellipse((n * .2, n * .2, n * .8, n * .8), fill=(34, 199, 122))
    g.polygon([(n * .42, n * .36), (n * .42, n * .64), (n * .66, n * .5)], fill=(255, 255, 255))
    im.save(f'site/icon-{n}.png')

app = {'name': 'Le Bureau Video', 'short_name': 'Le Bureau', 'start_url': './', 'scope': './',
       'display': 'standalone', 'background_color': '#101a22', 'theme_color': '#101a22',
       'icons': [{'src': f'icon-{n}.png', 'sizes': f'{n}x{n}', 'type': 'image/png'} for n in (192, 512)]}
with open('site/manifest.webmanifest', 'w') as f:
    json.dump(app, f)

# validation : accepter / refuser, puis partager vers TikTok
panel = '''<div id="val"><button class="b" id="yes">✅ نقبل</button><button class="b" id="no" style="background:#e5675a">❌ ما نقبلش</button>
<button class="b" id="send" style="display:none">📤 إرسال لتيك توك</button><div id="msg"></div></div>
<style>#val button{width:calc(100% - 2rem);border:0;font-size:1rem}#msg{padding:.5rem 1rem 1rem}</style>
<script>(()=>{const $=i=>document.getElementById(i);let file=null;
$('no').onclick=()=>{$('send').style.display='none';$('msg').textContent='❌ رفضتو. ما يتبعث شي.'};
$('yes').onclick=async()=>{$('msg').textContent='⏳ نحضّر الفيديو…';try{const r=await fetch("VIDEO");if(!r.ok)throw 0;
file=new File([await r.blob()],'video.mp4',{type:'video/mp4'});$('send').style.display='block';$('msg').textContent='✅ قبلتو. انزل على إرسال واختار TikTok.'}
catch(e){$('msg').textContent='⚠️ ما تحمّلش الفيديو، عاود.'}};
$('send').onclick=async()=>{if(navigator.canShare&&navigator.canShare({files:[file]})){try{await navigator.share({files:[file]})}catch(e){}}
else $('msg').textContent='استعمل «تحميل الفيديو» ومبعد حطو في تيك توك (حل الصفحة في Chrome).'};
})()</script>'''
page = page.replace('</main>', panel + '</main>')
head = ('<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icon-192.png">'
        '<meta name="theme-color" content="#101a22">')
page = page.replace('</head>', head + '</head>').replace('"VIDEO"', f'"{video}"').replace('DATE.', now + '.')
with open('site/index.html', 'w', encoding='utf-8') as f:
    f.write(page)
