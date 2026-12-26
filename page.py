import glob, os, datetime as dt
from zoneinfo import ZoneInfo

video = os.path.basename(sorted(glob.glob('site/*.mp4'))[-1])
now = dt.datetime.now(ZoneInfo('Africa/Tunis')).strftime('%d/%m %H:%M')
page = open('office.html', encoding='utf-8').read()
with open('site/index.html', 'w', encoding='utf-8') as f:
    f.write(page.replace('"VIDEO"', f'"{video}"').replace('DATE.', now + '.'))
