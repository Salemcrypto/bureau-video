# video de 60 s : generique + 1 info mondiale + economie et projets en Tunisie
import glob, json, os, subprocess
import urllib.request as u
from PIL import Image, ImageDraw

code = open('style.py', encoding='utf-8').read()
# police arabe Kufi (DejaVu pour les textes qu'elle ne sait pas ecrire)
FONT = '''def font(n, text=''):
    kufi = '/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf'
    if text and os.path.exists(kufi):
        k = ImageFont.truetype(kufi, n)
        none = bytes(k.getmask(chr(0xF0000)))
        if all(c == ' ' or bytes(k.getmask(c)) != none for c in text):
            return k
    return ImageFont.truetype(F, n)'''
for old, new in (('def font(n):\n    return ImageFont.truetype(F, n)', FONT),
                 ('font(size).getlength(text', 'font(size, text).getlength(text'), ('font=font(size)', 'font=font(size, text)'),
                 ('font(size).getlength(t,', 'font(size, text).getlength(t,'), ('* 84', '* 104')):
    assert old in code, old
    code = code.replace(old, new)
# memoire : les titres deja publies sont relus sur le site, pour ne pas les repeter
try:
    OLD = json.loads(u.urlopen('https://salemcrypto.github.io/bureau-video/seen.json', timeout=30).read())
except Exception as ex:
    print('seen.json', ex)
    OLD = []
USED = []


def same(a, b):
    a, b = set(a.split()), set(b.split())
    return len(a & b) > 0.6 * min(len(a), len(b))


def known(title):
    return any(same(title, t) for t in OLD + USED)


for old, new in (('or re.search(BAD, title)', 'or known(title) or re.search(BAD, title)'),
                 ('and not re.search(BAD, title)', 'and not known(title) and not re.search(BAD, title)'),
                 ('caption(g, 1260, title)', 'USED.append(title); caption(g, 1260, title)'),
                 ('when:1d', 'when:3d'),
                 ("query + ' when:3d'", "query + ('' if 'when:' in query else ' when:3d')"),
                 ('if thumb is None or', 'if not re.search(ONLY, title) or thumb is None or')):
    assert old in code, old
    code = code.replace(old, new)
a, b = code.index('tn = safe('), code.index("with open('segments.txt'")
body = '''
def tunisia(head, query, words, maximum):
    cards = []
    for title in headlines(query, ['تونس|التونسي|الدينار|ولاية', words], 30):
        if not known(title) and len(cards) < maximum:
            USED.append(title)
            im, g = layer(head)
            box(g, (60, 620, 1020, 1330))
            caption(g, 780, title, 60)
            cards.append(im)
    return cards

ECO = 'اقتصاد|الدينار|البنك|استثمار|تصدير|صادرات|أسعار|تضخم|المالية|مؤسس|فلاح|سياح|الفسفاط|الطاقة'
PRO = 'مشروع|مشاريع|استثمار|إنجاز|أشغال|تدشين|محطة|مصنع|الطريق|الميناء|المطار'
BBC = 'https://feeds.bbci.co.uk/arabic/'
NATURE = 'المناخ|مناخ|الاحتباس|فيضان|سيول|إعصار|عاصفة|زلزال|بركان|جفاف|حرائق|ثلوج|الحرارة|الطبيعة|البيئة|المحيط'
ONLY = ''
cards = safe(photo_news, BBC + 'rss.xml', 'خبر من العالم', 1)
ONLY = NATURE
nature = safe(photo_news, BBC + 'rss.xml', 'الطبيعة والمناخ', 2)
if len(nature) < 2:
    nature += safe(photo_news, BBC + 'scienceandtech/rss.xml', 'الطبيعة والمناخ', 2 - len(nature))
cards += nature
cards += safe(tunisia, 'اقتصاد تونس', 'تونس اقتصاد OR الدينار OR الاستثمار', ECO, 3)
cards += safe(tunisia, 'مشاريع تونسية', 'تونس مشروع OR مشاريع OR تدشين', PRO, 2)
cards += safe(tunisia, 'الصين واليابان وتونس', 'تونس الصين OR اليابان مشروع OR تعاون when:30d', 'الصين|الصيني|اليابان|الياباني', 2)

VERSES = [('إِنَّ فِي خَلْقِ السَّمَاوَاتِ وَالْأَرْضِ وَاخْتِلَافِ اللَّيْلِ وَالنَّهَارِ لَآيَاتٍ لِأُولِي الْأَلْبَابِ', 'آل عمران 190'),
          ('وَلَا تُفْسِدُوا فِي الْأَرْضِ بَعْدَ إِصْلَاحِهَا', 'الأعراف 56'),
          ('هُوَ أَنْشَأَكُمْ مِنَ الْأَرْضِ وَاسْتَعْمَرَكُمْ فِيهَا', 'هود 61')]
if cards:
    verse, ref = VERSES[int(os.environ.get('GITHUB_RUN_NUMBER', 0)) % len(VERSES)]
    im, g = layer('آية للتأمل')
    box(g, (60, 560, 1020, 1400))
    bottom = caption(g, 700, verse, 54)
    write(g, bottom + 90, ref, 46, GOLD)
    cards.append(im)
assert cards, 'aucune information'
NEWS = 53
scenes = [(c, NEWS // len(cards) + (k < NEWS % len(cards))) for k, c in enumerate(cards)]
'''
exec(compile(code[:a] + body + code[b:], 'style.py', 'exec'), {'__name__': '__main__', 'known': known, 'USED': USED})
with open('site/seen.json', 'w', encoding='utf-8') as f:
    json.dump((USED + OLD)[:300], f, ensure_ascii=False)

video = sorted(glob.glob('site/*.mp4'))[-1]

# volets rouge et or entre les informations
im = Image.new('RGBA', (2000, 1920), (0, 0, 0, 0))
g = ImageDraw.Draw(im)
for x, w, c in ((0, 420, (110, 24, 50)), (440, 130, (214, 178, 106)), (590, 620, (70, 12, 30)), (1230, 60, (214, 178, 106))):
    g.polygon([(x + 500, 0), (x + 500 + w, 0), (x + w, 1920), (x, 1920)], fill=c + (255,))
im.save('band.png')

t, cuts = 1.35, []
for s in open('segments.txt').read().split():
    cuts.append(t)
    t += int(s)
cuts.append(t)
x = '-2000'
for c in cuts:
    x = f'if(between(t,{c - .25},{c + .25}),-2000+3080*(t-{c - .25})/0.5,{x})'

norm = 'scale=1080:1920,fps=30,format=yuv420p,setsar=1'
graph = (f'[0:v]{norm}[a];[1:v]{norm}[b];[2:v]{norm}[c];[a][b][c]concat=n=3:v=1:a=0[j];'
         f"[j][3:v]overlay=x='{x}':y=0:eval=frame:shortest=1[v]")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'gen_debut.mp4', '-i', video, '-i', 'gen_fin.mp4', '-loop', '1', '-i', 'band.png',
                '-filter_complex', graph, '-map', '[v]', '-c:v', 'libx264', '-crf', '22', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', 'joint.mp4'], check=True)
os.replace('joint.mp4', video)
