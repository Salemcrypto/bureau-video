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
        if lines[-1] and font(size).getlength(t, direction='rtl') > W - 120:
            lines.append(w)
        else:
            lines[-1] = t
    return lines

def card(head, lines=(), color=(16, 24, 48)):
    im = Image.new('RGB', (W, H), color)
    g = ImageDraw.Draw(im)
    write(g, 300 if lines else H // 2, head, 90, (255, 196, 60))
    step = min(120, 1250 // max(len(lines), 1))
    for k, l in enumerate(lines):
        if l:
            write(g, 500 + k * step, l, 56)
    return im

def politics():
    out = []
    ns = '{http://search.yahoo.com/mrss/}thumbnail'
    for item in E.fromstring(get('https://feeds.bbci.co.uk/arabic/rss.xml')).iter('item'):
        title, thumb = clean(item.findtext('title')), item.find(ns)
        if thumb is None or not arabic(title) or re.search(BAD, title):
            continue
        url = thumb.get('url')
        for src in (url.replace('/240/', '/976/'), url):
            try:
                pic = Image.open(io.BytesIO(get(src))).convert('RGB')
                break
            except Exception:
                pic = None
        if pic:
            bg = ImageOps.fit(pic, (W, H)).filter(ImageFilter.GaussianBlur(30)).point(lambda v: v // 3)
            front = ImageOps.contain(pic, (W, 900))
            bg.paste(front, ((W - front.width) // 2, 220 + (900 - front.height) // 2))
            g = ImageDraw.Draw(bg)
            write(g, 130, 'أخبار العالم', 60, (255, 196, 60))
            for k, l in enumerate(wrap(title, 54)[:6]):
                write(g, 1240 + k * 90, l, 54)
            write(g, 1820, 'BBC عربي', 34, (255, 196, 60))
            out.append(bg)
        if len(out) == 2:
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
