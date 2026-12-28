# El zibda fi thawani : intro, voix off, outro, verset
import array, io, os, json, math, random, subprocess, wave, datetime as dt, urllib.request as u
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFont

W, H, R = 1080, 1920, 22050
GOLD, WHITE, NAVY, BLUE = (222, 184, 100), (255, 255, 255), (8, 14, 34), (20, 36, 74)
DEJA = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
KUFI = '/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf'
VOICE = 'ar-TN-HediNeural'   # voix de femme : ar-TN-ReemNeural

def js(url):
    return json.loads(u.urlopen(u.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read())

def font(n, t):
    if os.path.exists(KUFI):
        k = ImageFont.truetype(KUFI, n)
        none = bytes(k.getmask(chr(0xF0000)))
        if all(c == ' ' or bytes(k.getmask(c)) != none for c in t):
            return k
    return ImageFont.truetype(DEJA, n)

def write(g, x, y, t, n, color=WHITE, width=960):
    d = 'rtl' if any('\u0621' <= c <= '\u064a' for c in t) else 'ltr'
    while n > 20 and font(n, t).getlength(t, direction=d) > width:
        n -= 2
    g.text((x, y), t, font=font(n, t), fill=color, anchor='mm', direction=d)

def layer():
    im = Image.new('RGBA', (W, H))
    return im, ImageDraw.Draw(im)

def logo(g, y):
    g.rounded_rectangle((150, y - 210, 930, y + 210), 30, fill=BLUE, outline=GOLD, width=6)
    write(g, 540, y - 60, 'الزبدة', 190, GOLD, 700)
    write(g, 540, y + 120, 'في ثواني', 70, WHITE, 700)

def bandeau(g, t):
    g.rectangle((0, 1640, W, 1750), fill=(160, 24, 48))
    g.rectangle((0, 1630, W, 1640), fill=GOLD)
    write(g, 540, 1695, t, 48)

def intro():
    im, g = layer()
    logo(g, 640)
    g.arc((250, 1130, 830, 1650), 205, 335, fill=GOLD, width=6)
    for x, name in ((300, 'تونس'), (780, 'أوروبا وسويسرا')):
        g.ellipse((x - 18, 1262, x + 18, 1298), fill=WHITE)
        write(g, x, 1350, name, 48, WHITE, 330)
    write(g, 540, 1500, 'الزبدة في ثواني | بلا حشو', 58, GOLD)
    return im

def panel(head, rows, soon=False, foot=''):
    im, g = layer()
    write(g, 540, 300, head, 80, GOLD)
    for k, (t, sub) in enumerate(rows):
        y = 520 + k * 250
        g.rounded_rectangle((80, y, 1000, y + 210), 28, fill=BLUE, outline=GOLD, width=3)
        g.rectangle((975, y + 30, 990, y + 180), fill=GOLD)
        write(g, 540, y + 75, t, 62, WHITE, 840)
        write(g, 540, y + 160, sub, 40, (170, 190, 230), 840)
    if soon:
        write(g, 540, 1420, 'قريباً على صفحتنا', 50, GOLD)
    bandeau(g, foot)
    return im

def daily():
    rows = []
    try:
        r = js('https://open.er-api.com/v6/latest/USD')['rates']
        rows.append((f'الأورو {r["TND"] / r["EUR"]:.3f}', f'الدولار {r["TND"] / r["USD"]:.3f} - أسعار تقريبية'))
    except Exception as ex:
        print('change', ex)
    try:
        d = js('https://api.open-meteo.com/v1/forecast?latitude=36.8&longitude=10.18&current=temperature_2m&daily=precipitation_probability_max&timezone=Africa%2FTunis&forecast_days=1')
        rows.append(('طقس تونس', f'{round(d["current"]["temperature_2m"])}° واحتمال المطر {d["daily"]["precipitation_probability_max"][0] or 0}%'))
    except Exception as ex:
        print('meteo', ex)
    rows += [('نتائج الكرة', 'شكون ربح وشكون خسر'), ('أدوات التكنولوجيا', 'أفضل أدوات AI')]
    return panel('الخدمة اليومية', rows, foot='الكل في بلاصة وحدة')

def outro():
    im, g = layer()
    logo(g, 760)
    write(g, 540, 1200, 'المعلومة الصحيحة في وقتها', 58)
    bandeau(g, 'تابعنا وفعّل الجرس')
    return im

def verse():
    im, g = layer()
    for r in range(420, 0, -20):
        g.ellipse((540 - r, 960 - r, 540 + r, 960 + r), fill=(*GOLD, 4))
    write(g, 540, 930, 'وَقُل رَّبِّ زِدْنِي عِلْمًا', 90, GOLD)
    write(g, 540, 1100, 'طه 114', 44)
    return im

hook = panel('الزبدة اليوم', [('الأسعار', 'تونس وأوروبا'), ('الخريطة', 'تونس وسويسرا'), ('تذاكر الطيران', 'الفرص')], foot='بلا كثرة كلام')
special = panel('المحتوى الخاص', [('قداش يسوى؟', 'مقارنة بين تونس وأوروبا'), ('القوانين الجديدة', 'FCR، ديوانة، جباية'), ('رادار الفرص', 'أرخص التذاكر والمنح')], True, 'الزبدة')
# (image, duree minimale, texte lu)
scenes = [
    (intro(), 5, ''),
    (hook, 6, 'في عالم الأخبار المكررة، الوقت هو الفلوس. مرحبا بيكم في الموعد اليومي اللي يجيبلكم المعلومة الصحيحة، بلا كثرة كلام.'),
    (special, 11, 'قريباً: نقارنولكم الأسعار بالأرقام بين تونس وأوروبا، نفسرولكم القوانين الجديدة في ثواني، ونعسّولكم على أرخص التذاكر والفرص.'),
    (daily(), 8, 'مع سوم الصرف، تحذيرات الطقس، نتائج الكورة، وأحسن أدوات التكنولوجيا. الكل في بلاصة وحدة.'),
    (outro(), 8, 'المعلومة الصحيحة توصلك في وقتها. تابعنا وفعّل الجرس، وتبعنا كل يوم.'),
    (verse(), 4, ''),
]

# voix : votre enregistrement voix1.mp3 ... voix4.mp3, sinon voix de synthese
durations, voices, start = [], [], 0.0
for i, (im, least, text) in enumerate(scenes):
    length = least
    if text:
        n = i
        path = f'voix{n}.mp3'
        if not os.path.exists(path):
            path = f'tts{n}.mp3'
            subprocess.run(['edge-tts', '--voice', VOICE, '--text', text, '--write-media', path], check=True)
        sec = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path]))
        length = max(least, math.ceil(sec + .8))
        voices.append((path, int((start + .4) * 1000)))
    durations.append(length)
    start += length
total, end_music = start, start - durations[-1]

# effets : whoosh a chaque transition, bip flash info au debut ; silence pendant le verset
data = array.array('h', [0]) * int(total * R)
random.seed(2)
t0 = 0
for d in durations[:-1]:
    base_i = int(t0 * R)
    for k in range(int(.45 * R)):
        data[base_i + k] = int(random.uniform(-1, 1) * 4500 * math.sin(math.pi * k / (.45 * R)) ** 2)
    t0 += d
for b in (.55, .75, .95):
    for k in range(int(.11 * R)):
        data[int(b * R) + k] = int(7000 * math.sin(2 * math.pi * 1180 * k / R))
with wave.open('sfx.wav', 'wb') as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(R)
    w.writeframes(data.tobytes())

ramp = Image.linear_gradient('L').resize((W, H))
bg = Image.composite(Image.new('RGB', (W, H), (3, 5, 14)), Image.new('RGB', (W, H), NAVY), ramp)
g = ImageDraw.Draw(bg)
for y in range(-600, H, 240):
    g.line([(0, y + 600), (W, y)], fill=(34, 40, 66), width=2)
    g.line([(0, y + 620), (W, y + 20)], fill=(60, 50, 34), width=1)

inputs = ['-i', 'sfx.wav', '-stream_loop', '-1', '-i', 'music.mp3']
graph = f'[2:a]loudnorm=I=-16,volume=0.22,atrim=0:{end_music},afade=t=out:st={end_music - 2}:d=2[m];'
mix = '[1:a][m]'
for k, (path, ms) in enumerate(voices):
    inputs += ['-i', path]
    graph += f'[{3 + k}:a]loudnorm=I=-15,adelay={ms}:all=1[v{k}];'
    mix += f'[v{k}]'
graph += f'{mix}amix=inputs={2 + len(voices)}:normalize=0:duration=longest,alimiter=limit=0.95,apad[a]'
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', *inputs,
    '-filter_complex', graph, '-map', '0:v', '-map', '[a]', '-t', str(total), '-ar', '44100', '-c:v', 'libx264', '-crf', '23', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-movflags', '+faststart', 'zibda.mp4'], stdin=subprocess.PIPE)
for i, ((im, _, _), sec) in enumerate(zip(scenes, durations)):
    for k in range(sec * 30):
        pop = 1 - (1 - min(1, k / 15)) ** 3
        if i == len(scenes) - 1:
            f = Image.new('RGB', (W, H), (0, 0, 0))
            f.paste(im, (0, 0), im.getchannel('A').point(lambda a: int(a * pop)))
        else:
            f = bg.copy()
            f.paste(im, (int((1 - pop) * W), 0), im)
        p.stdin.write(f.tobytes())
p.stdin.close()
assert p.wait() == 0, 'ffmpeg'
print('duree', total)
