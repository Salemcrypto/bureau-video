# Video du matin : devises, or, crypto, meteo, football, ce jour-la, verset
import datetime as dt
from zoneinfo import ZoneInfo

src = open('robot.py', encoding='utf-8').read()
exec(src[:src.index('try:\n    OLD')])
exec(src[src.index('def picture'):src.index('def take(')])

now = dt.datetime.now(ZoneInfo('Africa/Tunis'))

def js(url):
    return json.loads(get(url))

def rows(head, lines, note):
    im = Image.new('RGBA', (W, H))
    g = ImageDraw.Draw(im)
    box(g, (90, 130, 990, 290))
    write(g, 210, head, 66)
    step = min(190, 1350 // max(len(lines), 1))
    for k, l in enumerate(lines):
        y = 440 + k * step
        box(g, (60, y - step // 2 + 12, 1020, y + step // 2 - 12))
        write(g, y, l, 50)
    write(g, 1850, note, 32, GOLD)
    return im

def money():
    r = js('https://open.er-api.com/v6/latest/USD')['rates']
    tnd = r['TND']
    lines = [f'{name}: {tnd / r[code]:.3f} دينار' for code, name in (('EUR', 'الأورو'), ('USD', 'الدولار'), ('GBP', 'الإسترليني'), ('CHF', 'الفرنك السويسري'), ('SAR', 'الريال السعودي'), ('LYD', 'الدينار الليبي'))]
    try:
        gram = js('https://api.gold-api.com/price/XAU')['price'] / 31.1035 * tnd
        lines.append(f'غرام الذهب 24: {gram:.0f} دينار')
    except Exception as ex:
        print('or', ex)
    return [rows('العملات والذهب', lines, 'أسعار عالمية تقريبية، موش سعر السوق ولا البنك')]

def crypto():
    d = js('https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum&vs_currencies=usd&include_24hr_change=true')
    lines = []
    for key, name in (('bitcoin', 'بيتكوين'), ('ethereum', 'إيثيريوم')):
        change = d[key]['usd_24h_change']
        lines += [f'{name}: {d[key]["usd"]:,.0f} دولار', f'{"ارتفاع" if change >= 0 else "انخفاض"} {abs(change):.1f}% في 24 ساعة']
    return [rows('العملات الرقمية', lines, 'المصدر: CoinGecko - ليست نصيحة مالية')]

def weather():
    cities = [('تونس', 36.8, 10.18), ('بنزرت', 37.27, 9.87), ('سوسة', 35.83, 10.64), ('صفاقس', 34.74, 10.76), ('القيروان', 35.68, 10.1), ('قابس', 33.88, 10.1), ('توزر', 33.92, 8.13)]
    lines = []
    for name, lat, lon in cities:
        d = js(f'https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=Africa%2FTunis&forecast_days=1')['daily']
        lines.append(f'{name}: {round(d["temperature_2m_max"][0])}° / {round(d["temperature_2m_min"][0])}° - مطر {d["precipitation_probability_max"][0] or 0}%')
    return [rows('طقس اليوم', lines, 'المصدر: Open-Meteo')]

def football():
    days = f'{now - dt.timedelta(days=1):%Y%m%d}-{now:%Y%m%d}'
    teams = {'Arsenal': 'أرسنال', 'Liverpool': 'ليفربول', 'Manchester City': 'مانشستر سيتي', 'Manchester United': 'مانشستر يونايتد', 'Chelsea': 'تشيلسي', 'Tottenham Hotspur': 'توتنهام',
             'Real Madrid': 'ريال مدريد', 'Barcelona': 'برشلونة', 'Atlético Madrid': 'أتلتيكو مدريد', 'Juventus': 'يوفنتوس', 'Internazionale': 'إنتر', 'AC Milan': 'ميلان',
             'Napoli': 'نابولي', 'Bayern Munich': 'بايرن ميونخ', 'Borussia Dortmund': 'دورتموند', 'Paris Saint-Germain': 'باريس', 'Marseille': 'مرسيليا'}
    lines = []
    for league in ('uefa.champions', 'eng.1', 'esp.1', 'ita.1', 'ger.1', 'fra.1'):
        try:
            for ev in js(f'https://site.api.espn.com/apis/site/v2/sports/soccer/{league}/scoreboard?dates={days}').get('events', []):
                c = sorted(ev['competitions'][0]['competitors'], key=lambda x: x['homeAway'] != 'home')
                names = [teams.get(x['team']['displayName']) for x in c]
                if ev['status']['type'].get('completed') and all(names):
                    lines.append(f'{names[0]} {c[0]["score"]}، {names[1]} {c[1]["score"]}')
        except Exception as ex:
            print(league, ex)
    return [rows('نتائج الكرة', lines[:7], 'البارح واليوم')] if lines else []

def on_this_day():
    events = js(f'https://ar.wikipedia.org/api/rest_v1/feed/onthisday/selected/{now:%m/%d}')['selected']
    for e in events:
        if re.search(BAD + '|قتل|مجزرة|حرب', e['text']):
            continue
        for page in e.get('pages', []):
            pic = picture(page.get('thumbnail', {}).get('source', ''))
            if pic:
                return [card('في مثل هذا اليوم', f'سنة {e["year"]}: {e["text"]}'[:200], pic, 'ويكيبيديا')]
    return []

def safe(f):
    try:
        return f()
    except Exception as ex:
        print(f.__name__, ex)
        return []

cards = safe(money) + safe(crypto) + safe(weather) + safe(football) + safe(on_this_day)
assert cards, 'aucune information'
verses = [('إِنَّ مَعَ الْعُسْرِ يُسْرًا', 'الشرح 6'), ('وَقُلْ رَبِّ زِدْنِي عِلْمًا', 'طه 114'), ('فَاذْكُرُونِي أَذْكُرْكُمْ', 'البقرة 152')]
verse, ref = verses[now.toordinal() % 3]
cards.append(card('آية اليوم', f'{verse} ({ref})'))
title = card('صباح الخير', f'معلومات اليوم {now:%d/%m/%Y}')

base = Image.composite(Image.new('RGB', (W, H), (78, 14, 34)), Image.new('RGB', (W, H), (10, 17, 32)),
                       Image.linear_gradient('L').rotate(90).resize((W, H)))
scenes = [(title, 2)] + [(c, 6) for c in cards]
total = sum(s for _, s in scenes)
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
    '-stream_loop', '-1', '-i', 'music.mp3', '-map', '0:v', '-map', '1:a', '-t', str(total), '-af', 'loudnorm=I=-16', '-ar', '44100',
    '-c:v', 'libx264', '-crf', '23', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-movflags', '+faststart', 'info.mp4'], stdin=subprocess.PIPE)
for im, s in scenes:
    for k in range(s * 30):
        f = base.copy()
        f.paste(im, (0, int((1 - min(1, k / 14)) ** 3 * 500)), im)
        p.stdin.write(f.tobytes())
p.stdin.close()
assert p.wait() == 0, 'ffmpeg'
