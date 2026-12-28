# majalla.py + la photo de chaque information en mouvement derriere le texte
m = open('majalla.py', encoding='utf-8').read()

MOTION = '''from PIL import ImageFilter
CACHE = {}

def motion(im, k, frames):
    pic = im.info.get('pic')
    if pic is None:
        return base.copy()
    if id(pic) not in CACHE:
        CACHE.clear()
        back = ImageOps.fit(pic, (270, 480)).filter(ImageFilter.GaussianBlur(5)).resize((W, H))
        CACHE[id(pic)] = (back.point(lambda v: int(v * .45)), ImageOps.fit(pic, (1400, 1190), Image.LANCZOS))
    back, big = CACHE[id(pic)]
    t = k / max(frames - 1, 1)
    w = 1400 - 280 * t
    h = w * 1190 / 1400
    x, y = (1400 - w) * t, (1190 - h) / 2
    f = back.copy()
    f.paste(big.resize((1080, 918), Image.BILINEAR, box=(x, y, x + w, y + h)), (0, 340))
    return f

'''

def rep(text, old, new):
    assert old in text, old
    return text.replace(old, new, 1)

m = rep(m, 'im.info.update(head=head, text=title)', 'im.info.update(head=head, text=title, pic=pic)')
a = m.index("        mask = Image.new('L', (940, 780), 0)")
b = m.index('        top = 1210', a)
m = m[:a] + m[b:]
m = rep(m, "exec(compile(code, 'mo9dem.py'", """code = code.replace('p = subprocess.Popen', MOTION + 'p = subprocess.Popen', 1)
assert '        f = base.copy()' in code
code = code.replace('        f = base.copy()', '        f = motion(im, k, sec * 30)', 1)
exec(compile(code, 'mo9dem.py'""")
exec(compile(m, 'majalla.py', 'exec'), {'__name__': '__main__', 'MOTION': MOTION})
