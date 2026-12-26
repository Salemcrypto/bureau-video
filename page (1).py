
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

head = ('<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icon-192.png">'
        '<meta name="theme-color" content="#101a22">')
page = page.replace('</head>', head + '</head>').replace('"VIDEO"', f'"{video}"').replace('DATE.', now + '.')
with open('site/index.html', 'w', encoding='utf-8') as f:
    f.write(page)
