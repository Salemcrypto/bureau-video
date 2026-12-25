import io, os, re, html, subprocess, datetime as dt, urllib.request as u, xml.etree.ElementTree as E
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, features

W, H, FPS, D = 1080, 1920, 30, 6
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
BAD = 'قتل|مقتل|وفاة|موت|جثة|انتحار|اغتصاب|ذبح|غرق|حادث|حرب|قصف|إيقاف|سجن|جريمة'
assert features.check('raqm'), 'libfribidi manquant'

def get(url):
    return u.urlopen(u.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read()

def image(url):
    im = Image.open(io.BytesIO(get(url))).convert('RGB')
    assert min(im.size) >= 80
    return im

def photo(link, thumb):
    # la photo de l'article lui-même, sinon la vignette du même article
    try:
        page = get(link).decode('utf-8', 'ignore')
        tag = next(t for t in re.findall(r'<meta[^>]+>', page) if re.search(r'["\']og:image["\']', t))
        src = html.unescape(re.search(r'content=["\']([^"\']+)', tag).group(1))
        return image(u.urljoin(link, src))
    except Exception as e:
        print('og:image', e)
    try:
        return image(thumb)
    except Exception as e:
        print('vignette', e)

def news():
    out = []
    for item in E.fromstring(get('https://trends.google.com/trending/rss?geo=TN')).iter('item'):
        for n in (c for c in item if c.tag.endswith('}news_item')):
            f = {c.tag.split('}')[-1]: (c.text or '').strip() for c in n}
            title = html.unescape(f.get('news_item_title', ''))
            if len(title.split()) < 4 or re.search(BAD, title):
                continue
            pic = photo(f.get('news_item_url', ''), f.get('news_item_picture', ''))
            if pic:
                out.append((title, f.get('news_item_source', ''), pic))
                break
        if len(out) == 3:
            break
    return out

def social():
    # sources.txt : t.me/nom (canal Telegram public) ou ID de chaîne YouTube (UC...)
    found = []
    lines = open('sources.txt', encoding='utf-8').read().split() if os.path.exists('sources.txt') else []
    limit = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=24)
    for src in lines:
        try:
            if src.startswith('UC'):
                root = E.fromstring(get('https://www.youtube.com/feeds/videos.xml?channel_id=' + src))
                ns = {'a': 'http://www.w3.org/2005/Atom', 'm': 'http://search.yahoo.com/mrss/'}
                who = root.findtext('a:title', src, ns) + ' - YouTube'
                for e in root.findall('a:entry', ns):
                    found.append((e.findtext('a:published', '', ns), e.findtext('a:title', '', ns), who,
                                  e.find('.//m:thumbnail', ns).get('url')))
            elif src.startswith('t.me/'):
                name = src.split('/')[-1]
                page = get('https://t.me/s/' + name).decode('utf-8', 'ignore')
                for post in page.split('tgme_widget_message_wrap')[1:]:
                    pic = re.search(r"message_photo_wrap[^>]*background-image:url\('([^']+)'\)", post)
                    text = re.search(r'message_text[^>]*>(.*?)</div>', post, re.S)
                    when = re.search(r'<time datetime="([^"]+)"', post)
                    if pic and text and when:
                        first = re.split(r'<br\s*/?>', text.group(1))[0]
                        title = html.unescape(re.sub('<[^>]+>', '', first)).strip()
                        found.append((when.group(1), title, name + ' - Telegram', pic.group(1)))
        except Exception as ex:
            print(src, ex)
    out, seen = [], set()
    for when, title, who, url in sorted(found, key=lambda x: dt.datetime.fromisoformat(x[0]), reverse=True):
        if dt.datetime.fromisoformat(when) < limit or who in seen or not 4 <= len(title.split()) <= 30 or re.search(BAD, title):
            continue
        try:
            out.append((title, who, image(url)))
            seen.add(who)
        except Exception as ex:
            print(url, ex)
        if len(out) == 2:
            break
    return out

def font(n):
    return ImageFont.truetype(F, n)

def way(s):
    return 'rtl' if re.search('[\u0600-\u06ff]', s) else 'ltr'

def wrap(text, size):
    lines = ['']
    for word in text.split():
        test = (lines[-1] + ' ' + word).strip()
        if lines[-1] and font(size).getlength(test, direction=way(text)) > W - 120:
            lines.append(word)
        else:
            lines[-1] = test
    return lines

def write(g, y, text, size, color=(255, 255, 255)):
    g.text((W // 2, y), text, font=font(size), fill=color, anchor='mm', direction=way(text))

def scene(title, source, pic):
    bg = ImageOps.fit(pic, (W, H)).filter(ImageFilter.GaussianBlur(30)).point(lambda v: v // 3)
    front = ImageOps.contain(pic, (W, 900))
    bg.paste(front, ((W - front.width) // 2, 200 + (900 - front.height) // 2))
    g = ImageDraw.Draw(bg)
    size = 60
    while len(wrap(title, size)) > 5 and size > 34:
        size -= 4
    for k, line in enumerate(wrap(title, size)):
        write(g, 1220 + k * int(size * 1.6), line, size)
    write(g, 1780, source, 36, (255, 196, 60))
    return bg

def card(text):
    im = Image.new('RGB', (W, H), (16, 24, 48))
    write(ImageDraw.Draw(im), H // 2, text, 90)
    return im

items = social()
try:
    items += news()[:3 - len(items)]
except Exception as ex:
    print('trends', ex)
assert items, 'aucun titre avec sa photo'
scenes = [(card('أخبار اليوم'), 2)] + [(scene(*i), D) for i in items] + [(card('شنوّة رأيك؟'), 3)]

name = f'{dt.datetime.now():%Y-%m-%d_%Hh%M}.mp4'
os.makedirs('site', exist_ok=True)
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
    '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
    '-movflags', '+faststart', f'site/{name}'], stdin=subprocess.PIPE)
for im, seconds in scenes:
    frame = im.tobytes()
    for _ in range(seconds * FPS):
        p.stdin.write(frame)
p.stdin.close()
assert p.wait() == 0, 'ffmpeg'

with open('site/index.html', 'w', encoding='utf-8') as f:
    f.write(f'''<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>أخبار اليوم</title>
<body style="background:#101830;color:#fff;text-align:center;font-family:sans-serif">
<video src="{name}" controls playsinline style="max-width:100%;max-height:80vh"></video>
<p><a style="color:#ffc43c" href="{name}" download>تحميل الفيديو</a></p>''')
