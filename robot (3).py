import time
# Robot unique : environ 10 informations avec photo, toutes rubriques, video de 60 s
import io, os, re, json, html, subprocess, datetime as dt, urllib.parse, urllib.request as u, xml.etree.ElementTree as E
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H, FPS, TOTAL = 1080, 1920, 30, 10
GOLD, RED, NAVY = (214, 178, 106), (110, 24, 50), (18, 28, 48)
DEJA = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
KUFI = '/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf'
BAD = 'انتحار|اغتصاب|جثة|جثث|ذبح|أشلاء'
BBC = 'https://feeds.bbci.co.uk/arabic/'
SITE = 'https://salemcrypto.github.io/bureau-video/'

def get(url):
    return u.urlopen(u.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read()

TAJAWAL = 'Tajawal-ExtraBold.ttf'  # police arabe professionnelle (Google Fonts, licence OFL)
if not os.path.exists(TAJAWAL):
    try:
        data = get('https://raw.githubusercontent.com/google/fonts/main/ofl/tajawal/' + TAJAWAL)
        open(TAJAWAL, 'wb').write(data)
    except Exception as ex:
        print('police', ex)

def font(n, text):
    for path in (TAJAWAL, KUFI):
        if os.path.exists(path):
            k = ImageFont.truetype(path, n)
            none = bytes(k.getmask(chr(0xF0000)))
            if all(c.isspace() or bytes(k.getmask(c)) != none for c in text):
                return k
    return ImageFont.truetype(DEJA, n)

try:
    OLD = json.loads(get(SITE + 'seen.json?t=' + os.environ.get('GITHUB_RUN_ID', '0')))
except Exception as ex:
    print('seen.json', ex)
    OLD = []
USED = []

def same(a, b):
    a, b = set(a.split()), set(b.split())
    return len(a & b) > 0.6 * min(len(a), len(b))

def taken(title, old_ok):
    return any(same(title, t) for t in USED + ([] if old_ok else OLD))

def items(url):
    for item in E.fromstring(get(url)).iter('item'):
        f = {c.tag.split('}')[-1]: c for c in item}
        val = lambda k: html.unescape((f[k].text or '').strip()) if k in f else ''
        image = f['thumbnail'].get('url', '') if 'thumbnail' in f else val('Image')
        yield val('title'), val('description'), image, val('Source')

def picture(src):
    if not src:
        return None
    src = src.replace('http://', 'https://')
    if 'bing.com/th' in src:
        tries = [src + '&w=880&h=760&c=14', src]
    else:
        tries = [src.replace('/240/', '/976/'), src]
    for s in tries:
        try:
            pic = Image.open(io.BytesIO(get(s))).convert('RGB')
            if min(pic.size) >= 90:
                return pic
        except Exception as ex:
            print('photo', ex)
    return None

def wrap(text, size):
    lines = ['']
    for w in text.split():
        t = (lines[-1] + ' ' + w).strip()
        if lines[-1] and font(size, text).getlength(t, direction='rtl') > W - 180:
            lines.append(w)
        else:
            lines[-1] = t
    return lines

def write(g, y, text, size, color=(255, 255, 255)):
    while size > 24 and font(size, text).getlength(text, direction='rtl') > W - 120:
        size -= 2
    g.text((W // 2, y), text, font=font(size, text), fill=color, anchor='mm', direction='rtl',
           stroke_width=max(1, size // 30), stroke_fill=(0, 0, 0))

def box(g, xy):
    g.rectangle(xy, fill=NAVY + (235,), outline=(70, 80, 105), width=2)
    x0, y0, x1, y1 = xy
    for x, y, dx, dy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        g.line([(x + dx * 70, y), (x, y), (x, y + dy * 70)], fill=GOLD, width=8)

def card(head, title, pic=None, source=''):
    im = Image.new('RGBA', (W, H))
    g = ImageDraw.Draw(im)
    box(g, (90, 130, 990, 290))
    write(g, 210, head, 94)
    if pic:
        box(g, (70, 370, 1010, 1190))
        im.paste(ImageOps.fit(pic, (880, 760)), (100, 400))
        top = 1230
    else:
        top = 700
    size, most = (80, 4) if pic else (92, 6)
    while size > 48 and len(wrap(title, size)) > most:
        size -= 4
    lines, step = wrap(title, size), int(size * 1.7)
    g.rectangle((60, top, 1020, top + len(lines) * step + 40), fill=RED + (245,), outline=GOLD, width=4)
    for k, l in enumerate(lines):
        write(g, top + 20 + step // 2 + k * step, l, size)
    if source:
        write(g, 1860, 'المصدر: ' + source, 40, GOLD)
    return im

def take(head, url, maximum, must='', old_ok=False, need_photo=True, default=''):
    out = []
    try:
        for title, desc, image, source in items(url):
            if len(out) >= maximum:
                break
            if not default:
                title, source = title.rsplit(' - ', 1)[0], source
            arabic = len(re.findall('[ء-ي]', title)) > 3 * len(re.findall('[A-Za-z]', title))
            if not arabic or re.search(BAD, title) or taken(title, old_ok) or not re.search(must, title + ' ' + desc):
                continue
            pic = picture(image)
            if need_photo and not pic:
                continue
            USED.append(title)
            out.append(card(head, title, pic, source or default))
    except Exception as ex:
        print('source', url[:60], ex)
    return out

def bing(q):
    return 'https://www.bing.com/news/search?format=rss&setlang=ar&q=' + urllib.parse.quote(q)

def google(q):
    return 'https://news.google.com/rss/search?hl=ar&gl=TN&ceid=TN:ar&q=' + urllib.parse.quote(q + ' when:3d')

def section(head, q, maximum, must):
    cards = take(head, bing(q), maximum, must, default='Bing News')
    cards += take(head, google(q), maximum - len(cards), must, need_photo=False)
    print(head, len(cards))
    return cards

# programme selon l'heure de Tunis : le matin leger, ensuite politique, sport, economie, monde
HOUR = int(os.environ.get('HEURE') or time.gmtime(time.time() + 3600).tm_hour)
MATIN = 4 <= HOUR < 12
ALLOW = {'أخبار تونس', 'عاجل في تونس', 'سياسة تونس', 'اقتصاد ومالية', 'سويسرا', 'الأجانب في سويسرا', 'باطو تونس'}
any_take = take

def take(head, *a, **k):
    return any_take(head, *a, **k) if head in ALLOW else []

# seulement la Tunisie et la Suisse : meteo et change en chiffres reels
def meteo(head, towns):
    out = []
    for name, lat, lon in towns:
        try:
            d = json.loads(get(f'https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}'
                               '&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=auto&forecast_days=1'))['daily']
            rain = d['precipitation_probability_max'][0] or 0
            out.append(f"{name}: من {round(d['temperature_2m_min'][0])} إلى {round(d['temperature_2m_max'][0])} درجة، مطر {rain}٪.")
        except Exception as ex:
            print('meteo', name, ex)
    return [card(head, ' '.join(out), None, 'Open-Meteo')] if out else []

def change():
    try:
        r = json.loads(get('https://open.er-api.com/v6/latest/CHF'))['rates']
        text = f"1 فرنك سويسري = {r['TND']:.3f} دينار تونسي. 1 يورو = {r['TND'] / r['EUR']:.3f} دينار."
        return [card('سعر الصرف', text, None, 'ExchangeRate-API')]
    except Exception as ex:
        print('change', ex)
        return []

morning = (meteo('الطقس في تونس', [('تونس', 36.8, 10.18), ('سوسة', 35.83, 10.64), ('صفاقس', 34.74, 10.76)]) +
           meteo('الطقس في سويسرا', [('لاشو دو فون', 47.1, 6.83), ('جنيف', 46.2, 6.14), ('زوريخ', 47.37, 8.54)]) +
           change())

cards = morning + take('من العالم', BBC + 'rss.xml', 1, default='BBC عربي')
cards += section('أخبار تونس', 'تونس', 2, 'تونس')
cards += section('اقتصاد ومشاريع', 'تونس اقتصاد مشروع استثمار', 2, 'تونس')
cards += section('تونس والعالم', 'تونس الصين اليابان تركيا أمريكا تعاون', 1, 'تونس')
cards += section('رياضة', 'الرياضة التونسية الترجي', 1, 'تونس|الترجي|الإفريقي|النجم')
nature = 'المناخ|فيضان|سيول|إعصار|عاصفة|زلزال|بركان|جفاف|حرائق|ثلوج|الطبيعة|البيئة'
cards += take('الطبيعة والمناخ', BBC + 'rss.xml', 1, nature, default='BBC عربي')
cards += section('سياسة تونس', 'تونس الحكومة البرلمان', 2, 'تونس')
cards += section('اقتصاد ومالية', 'تونس البنك المركزي المالية الدينار', 2, 'تونس|الدينار')
cards += section('الأجانب في سويسرا', 'سويسرا المهاجرين الأجانب الإقامة قانون', 2, 'سويسرا|السويسري')
cards += section('سويسرا', 'سويسرا اليوم', 2, 'سويسرا|السويسري|جنيف')
cards += section('باطو تونس', 'التونسيين بالخارج الملاحة تذاكر الباخرة', 1, 'الملاحة|باخرة|بواخر|التونسيين بالخارج|التونسيين في الخارج')
# nouvelles choisies a la main : date limite|rubrique|titre|source, une par ligne dans akhbari.txt
if os.path.exists('akhbari.txt'):
    today = time.strftime('%Y-%m-%d', time.gmtime(time.time() + 3600))
    rows = [l.split('|') for l in open('akhbari.txt', encoding='utf-8').read().splitlines() if l.count('|') == 3]
    new = [r for r in rows if today <= r[0].strip() and not taken(r[2], False)]
    USED.extend(r[2] for r in new)  # une seule fois, pas a chaque video
    cards[:0] = [card(h, t, None, src) for until, h, t, src in new]
# complement garanti : d'abord les nouveautes, puis les anciennes
for old_ok in (False, True):
    for feed, head in (('rss.xml', 'أخبار منوعة'), ('business/rss.xml', 'اقتصاد'), ('scienceandtech/rss.xml', 'علوم وتكنولوجيا')):
        cards += take(head, BBC + feed, min(2, TOTAL - 1 - len(cards)), old_ok=old_ok, default='BBC عربي')
assert cards, 'aucune information'
verses = [('إِنَّ فِي خَلْقِ السَّمَاوَاتِ وَالْأَرْضِ وَاخْتِلَافِ اللَّيْلِ وَالنَّهَارِ لَآيَاتٍ لِأُولِي الْأَلْبَابِ', 'آل عمران 190'),
          ('وَلَا تُفْسِدُوا فِي الْأَرْضِ بَعْدَ إِصْلَاحِهَا', 'الأعراف 56'),
          ('هُوَ أَنْشَأَكُمْ مِنَ الْأَرْضِ وَاسْتَعْمَرَكُمْ فِيهَا', 'هود 61')]
verse, ref = verses[int(os.environ.get('GITHUB_RUN_NUMBER', 0)) % 3]
cards.append(card('آية للتأمل', verse))
write(ImageDraw.Draw(cards[-1]), 1300, ref, 44, GOLD)
print('TOTAL', len(cards))

os.makedirs('site', exist_ok=True)
base = Image.composite(Image.new('RGB', (W, H), (78, 14, 34)), Image.new('RGB', (W, H), (10, 17, 32)),
                       Image.linear_gradient('L').rotate(90).resize((W, H)))
band = Image.new('RGBA', (2000, H))
g = ImageDraw.Draw(band)
for x, w, c in ((0, 420, RED), (440, 130, GOLD), (590, 620, (70, 12, 30)), (1230, 60, GOLD)):
    g.polygon([(x + 500, 0), (x + 500 + w, 0), (x + w, H), (x, H)], fill=c + (255,))
band.save('band.png')

p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
    '-i', '-', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', 'news.mp4'], stdin=subprocess.PIPE)
frames = 53 * FPS
cuts, start = [1.35], 0
for i, im in enumerate(cards):
    end = frames * (i + 1) // len(cards)
    for k in range(end - start):
        f = base.copy()
        f.paste(im, (0, int((1 - min(1, k / 14)) ** 3 * 500)), im)
        p.stdin.write(f.tobytes())
    start = end
    cuts.append(1.35 + end / FPS)
p.stdin.close()
assert p.wait() == 0, 'ffmpeg'

x = '-2000'
for c in cuts:
    x = f'if(between(t,{c - .25:.2f},{c + .25:.2f}),-2000+3080*(t-{c - .25:.2f})/0.5,{x})'
norm = 'scale=1080:1920,fps=30,format=yuv420p,setsar=1'
graph = (f'[0:v]{norm}[a];[1:v]{norm}[b];[2:v]{norm}[c];[a][b][c]concat=n=3:v=1:a=0[j];'
         f"[j][3:v]overlay=x='{x}':y=0:eval=frame:shortest=1[v]")
name = f'site/{dt.datetime.now():%Y-%m-%d_%Hh%M}.mp4'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'gen_debut.mp4', '-i', 'news.mp4', '-i', 'gen_fin.mp4', '-loop', '1', '-i', 'band.png',
                '-filter_complex', graph, '-map', '[v]', '-c:v', 'libx264', '-crf', '22', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', name], check=True)
with open('site/seen.json', 'w', encoding='utf-8') as f:
    json.dump((USED + OLD)[:300], f, ensure_ascii=False)
