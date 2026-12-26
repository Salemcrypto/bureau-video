import glob, os, datetime as dt
from zoneinfo import ZoneInfo

video = os.path.basename(sorted(glob.glob('site/*.mp4'))[-1])
now = dt.datetime.now(ZoneInfo('Africa/Tunis')).strftime('%d/%m %H:%M')
# prend la version la plus récente du bureau, même si le nom contient (1), (2)...
pages = [open(p, encoding='utf-8').read() for p in glob.glob('office*.html')]
page = max(pages, key=lambda s: ("'Telegram'" in s, "id:'boss'" in s, len(s)))
with open('site/index.html', 'w', encoding='utf-8') as f:
    f.write(page.replace('"VIDEO"', f'"{video}"').replace('DATE.', now + '.'))
