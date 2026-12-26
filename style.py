import io, os, re, json, html, subprocess, datetime as dt, urllib.parse, urllib.request as u, xml.etree.ElementTree as E
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

W, H, FPS = 1080, 1920, 30
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
BAD = 'انتحار|اغتصاب|جثة|جثث|ذبح|أشلاء'
TUN = 'الترجي|النادي الإفريقي|النادي الأفريقي|النجم الساحلي|الصفاقسي|المنستيري|البنزرتي|بنقردان|الملعب التونسي|المنتخب التونسي|مستقبل المرسى|جرجيس|قابس|سليمان|المتلوي'
WIN = 'يفوز|فاز|فوز|ينتصر|انتصر|انتصار|تعادل|يهزم|هزيمة|يتغلب|تغلب|خسر|يخسر'
TEAMS = {'Arsenal': 'أرسنال', 'Liverpool': 'ليفربول', 'Manchester City': 'مانشستر سيتي', 'Manchester United': 'مانشستر يونايتد',
    'Chelsea': 'تشيلسي', 'Tottenham Hotspur': 'توتنهام', 'Newcastle United': 'نيوكاسل', 'Aston Villa': 'أستون فيلا',
    'Real Madrid': 'ريال مدريد', 'Barcelona': 'برشلونة', 'Atlético Madrid': 'أتلتيكو مدريد', 'Sevilla': 'إشبيلية', 'Valencia': 'فالنسيا',
    'Juventus': 'يوفنتوس', 'Internazionale': 'إنتر ميلان', 'AC Milan': 'ميلان', 'Napoli': 'نابولي', 'AS Roma': 'روما', 'Lazio': 'لاتسيو',
    'Bayern Munich': 'بايرن ميونخ', 'Borussia Dortmund': 'دورتموند', 'Bayer Leverkusen': 'ليفركوزن', 'RB Leipzig': 'لايبزيغ',
    'Paris Saint-Germain': 'باريس سان جيرمان', 'Marseille': 'مرسيليا', 'AS Monaco': 'موناكو', 'Lyon': 'ليون', 'Lille': 'ليل'}

def get(url):
    return u.urlopen(u.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read()

def clean(t):
    return html.unescape(t or '').strip()

def arabic(t):
    return len(re.findall('[\u0621-\u064a]', t)) > len(re.findall('[A-Za-z]', t)) * 3

def font(n):
    return ImageFont.truetype(F, n)

def write(g, y, text, size=60, color=(255, 255, 255)):
    while size > 24 and font(size).getlength(text, direction='rtl') > W - 100:
        size -= 2
    g.text((W // 2, y), text, font=font(size), fill=color, anchor='mm', direction='rtl')

def wrap(text, size):
    lines = ['']
    for w in text.split():
        t = (lines[-1] + ' ' + w).strip()
        if lines[-1] and font(size).getlength(t, direction='rtl') > W - 240:
            lines.append(w)
        else:
            lines[-1] = t
    return lines

GOLD, RED = (214, 178, 106), (110, 24, 50)

def box(g, xy, fill=(18, 28, 48, 235), corner=70):
    g.rectangle(xy, fill=fill, outline=(70, 80, 105), width=2)
    x0, y0, x1, y1 = xy
    for x, y, dx, dy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        g.line([(x + dx * corner, y), (x, y), (x, y + dy * corner)], fill=GOLD, width=8)

def layer(head=None):
    im = Image.new('RGBA', (W, H))
    g = ImageDraw.Draw(im)
    if head:
        box(g, (90, 130, 990, 290))
        write(g, 210, head, 70)
    return im, g

def caption(g, y, text, size=52):
    lines = wrap(text, size)[:4]
    bottom = y + len(lines) * 84 + 50
    g.rectangle((90, y, 990, bottom), fill=RED + (245,), outline=GOLD, width=3)
    for k, l in enumerate(lines):
        write(g, y + 66 + k * 84, l, size)
    return bottom

def big(*words):
    im, g = layer()
    box(g, (170, 620, 910, 1270), corner=120)
    for k, w in enumerate(words):
        write(g, 945 + (k - (len(words) - 1) / 2) * 230, w, 170, (245, 225, 180))
    return im

def photo_news(feed, head, maximum):
    out = []
    ns = '{http://search.yahoo.com/mrss/}thumbnail'
    for item in E.fromstring(get(feed)).iter('item'):
        title, thumb = clean(item.findtext('title')), item.find(ns)
        if thumb is None or not arabic(title) or re.search(BAD, title):
            continue
        url, pic = thumb.get('url'), None
        for src in (url.replace('/240/', '/976/'), url):
            try:
                pic = Image.open(io.BytesIO(get(src))).convert('RGB')
                break
            except Exception:
                pass
        if pic:
            im, g = layer(head)
            box(g, (70, 370, 1010, 1190))
            im.paste(ImageOps.fit(pic, (880, 760)), (100, 400))
            caption(g, 1260, title)
            write(g, 1750, 'المصدر: BBC عربي', 34, GOLD)
            out.append(im)
        if len(out) == maximum:
            break
    return out

def world_results():
    today = dt.datetime.now(dt.timezone.utc)
    days = f'{today - dt.timedelta(days=1):%Y%m%d}-{today:%Y%m%d}'
    rows = []
    for league in ('uefa.champions', 'eng.1', 'esp.1', 'ita.1', 'ger.1', 'fra.1'):
        try:
            data = json.loads(get(f'https://site.api.espn.com/apis/site/v2/sports/soccer/{league}/scoreboard?dates={days}'))
            for ev in data.get('events', []):
                if not ev['status']['type'].get('completed'):
                    continue
                c = sorted(ev['competitions'][0]['competitors'], key=lambda x: x['homeAway'] != 'home')
                names = [TEAMS.get(x['team']['displayName']) for x in c]
                if all(names):
                    rows.append((names, c[0]['score'], c[1]['score']))
        except Exception as ex:
            print(league, ex)
    if not rows:
        return []
    im, g = layer('نتائج الكرة العالمية')
    for k, (names, a, b) in enumerate(rows[:6]):
        y = 440 + k * 215
        box(g, (50, y - 75, 1030, y + 75), corner=30)
        g.rectangle((430, y - 55, 650, y + 55), fill=(245, 240, 230))
        for x, t, c in ((600, a, (20, 20, 30)), (540, '-', (20, 20, 30)), (480, b, (20, 20, 30))):
            g.text((x, y), str(t), font=font(58), fill=c, anchor='mm')
        for x, name in ((840, names[0]), (240, names[1])):
            size = 50
            while font(size).getlength(name, direction='rtl') > 340:
                size -= 2
            g.text((x, y), name, font=font(size), fill='white', anchor='mm', direction='rtl')
    return [im]

def headlines(query, must, maximum):
    url = 'https://news.google.com/rss/search?hl=ar&gl=TN&ceid=TN:ar&q=' + urllib.parse.quote(query + ' when:1d')
    out = []
    for item in E.fromstring(get(url)).iter('item'):
        title = clean(item.findtext('title')).rsplit(' - ', 1)[0]
        if arabic(title) and all(re.search(m, title) for m in must) and not re.search(BAD, title):
            out.append(title)
        if len(out) == maximum:
            break
    return out

def news_card(head, titles):
    if not titles:
        return []
    im, g = layer(head)
    y = 390
    for t in titles:
        y = caption(g, y, t, 48) + 45
    return [im]

def weather():
    cities = [('تونس', 36.8, 10.18), ('بنزرت', 37.27, 9.87), ('سوسة', 35.83, 10.64), ('صفاقس', 34.74, 10.76), ('القيروان', 35.68, 10.1), ('قابس', 33.88, 10.1), ('توزر', 33.92, 8.13)]
    im, g = layer('طقس اليوم في تونس')
    for k, (name, lat, lon) in enumerate(cities):
        d = json.loads(get(f'https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=Africa%2FTunis&forecast_days=1'))['daily']
        y = 420 + k * 185
        box(g, (70, y - 70, 1010, y + 70), corner=30)
        g.text((950, y), name, font=font(52), fill=GOLD, anchor='rm', direction='rtl')
        g.text((110, y), f'{round(d["temperature_2m_max"][0])}° / {round(d["temperature_2m_min"][0])}°', font=font(56), fill='white', anchor='lm')
        g.text((500, y), f'مطر {d["precipitation_probability_max"][0] or 0}%', font=font(40), fill='white', anchor='mm', direction='rtl')
    return [im]

def safe(f, *a):
    try:
        return f(*a)
    except Exception as ex:
        print(f.__name__, ex)
        return []

tn = safe(headlines, '"الترجي" OR "النادي الإفريقي" OR "النجم الساحلي" OR "الصفاقسي" OR "المنتخب التونسي"', [TUN, WIN], 3)
BBC = 'https://feeds.bbci.co.uk/arabic/'
body = [(c, 5) for c in safe(photo_news, BBC + 'rss.xml', 'أخبار العالم', 2)]
body += [(c, 5) for c in safe(world_results) + news_card('نتائج الكرة التونسية', tn)]
body += [(c, 4) for c in safe(photo_news, BBC + 'business/rss.xml', 'اقتصاد ومال', 1) + safe(photo_news, BBC + 'scienceandtech/rss.xml', 'تكنولوجيا وعلوم', 1)]
body += [(c, 5) for c in safe(weather)]
assert body, 'aucune information'
scenes = [(big('أخبار', 'اليوم'), 2)] + body + [(big('شنوّة', 'رأيك؟'), 2), (big('تابعونا', 'للمزيد'), 2)]
with open('segments.txt', 'w') as f:
    f.write(' '.join(str(s) for _, s in scenes))

# fond anime : degrade bleu nuit / bordeaux et poussiere doree
ramp = Image.linear_gradient('L').rotate(90).resize((W, H))
base = Image.composite(Image.new('RGB', (W, H), (78, 14, 34)), Image.new('RGB', (W, H), (10, 17, 32)), ramp)
g = ImageDraw.Draw(base)
for y in range(0, H, 160):
    g.line([(0, y + 300), (W, y)], fill=(48, 34, 56), width=2)
dots = [((i * 397) % W, (i * 733) % H, 2 + i % 4, 20 + i % 50) for i in range(70)]

name = f'{dt.datetime.now():%Y-%m-%d_%Hh%M}.mp4'
os.makedirs('site', exist_ok=True)
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
    '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'site/{name}'], stdin=subprocess.PIPE)
n = 0
for im, seconds in scenes:
    for k in range(seconds * FPS):
        frame = base.copy()
        g = ImageDraw.Draw(frame)
        for x, y, r, v in dots:
            py = (y - n * v / FPS) % H
            g.ellipse((x, py, x + r, py + r), fill=GOLD)
        ease = (1 - min(1, k / (FPS * .45))) ** 3
        frame.paste(im, (0, int(ease * 500)), im)
        p.stdin.write(frame.tobytes())
        n += 1
p.stdin.close()
assert p.wait() == 0, 'ffmpeg'
