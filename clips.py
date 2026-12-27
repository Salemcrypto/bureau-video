# robot.py + une sequence video d'illustration (Pixabay) derriere chaque information
import glob, os

code = open('robot.py', encoding='utf-8').read()

CLIPS = '''
QUERIES = {'من العالم': 'world city', 'أخبار تونس': 'tunisia', 'اقتصاد ومشاريع': 'construction industry',
    'تونس والعالم': 'cargo port', 'رياضة': 'football stadium', 'الطبيعة والمناخ': 'storm weather',
    'أخبار منوعة': 'city street', 'اقتصاد': 'finance market', 'علوم وتكنولوجيا': 'technology'}

def clip(head, i):
    key = os.environ.get('PIXABAY_KEY', '').strip()
    if not key or head not in QUERIES:
        return []
    try:
        hits = json.loads(get('https://pixabay.com/api/videos/?per_page=20&safesearch=true&key=' + key + '&q=' + urllib.parse.quote(QUERIES[head])))['hits']
        hit = hits[(int(os.environ.get('GITHUB_RUN_NUMBER', 0)) + i) % len(hits)]
        v = hit['videos']
        url = (v.get('medium') or {}).get('url') or v['small']['url']
        with open('clip.mp4', 'wb') as f:
            f.write(get(url))
        raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', 'clip.mp4', '-t', '6', '-an',
            '-vf', 'fps=30,scale=880:760:force_original_aspect_ratio=increase,crop=880:760', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
            capture_output=True, check=True).stdout
        size = 880 * 760 * 3
        return [raw[n:n + size] for n in range(0, len(raw) - size + 1, size)]
    except Exception as ex:
        print('clip', head, type(ex).__name__)
        return []

os.makedirs('site', exist_ok=True)
'''

def rep(old, new):
    global code
    assert old in code, old
    code = code.replace(old, new, 1)

rep('    if pic:\n        box(g, (70, 370, 1010, 1190))\n        im.paste(', "    if pic or head != 'آية للتأمل':\n        box(g, (70, 370, 1010, 1190))\n        if pic:\n            im.paste(")
rep('    return im\n\ndef take(', "    im.info['head'] = head\n    return im\n\ndef take(")
rep("os.makedirs('site', exist_ok=True)\n", CLIPS)
rep('    for k in range(end - start):\n', "    film = clip(im.info['head'], i)\n    print(im.info['head'], 'images video :', len(film))\n    for k in range(end - start):\n")
rep('        p.stdin.write(f.tobytes())\n', """        if film:
            y = int((1 - min(1, k / 14)) ** 3 * 500) + 400
            f.paste(Image.frombytes('RGB', (880, 760), film[k % len(film)]), (100, y))
            write(ImageDraw.Draw(f), y + 720, 'صور توضيحية', 30, GOLD)
        p.stdin.write(f.tobytes())
""")
exec(compile(code, 'robot.py', 'exec'), {'__name__': '__main__'})
