# mo9dem.py avec un habillage clair "magazine" et une voix ElevenLabs si la cle existe
code = open('mo9dem.py', encoding='utf-8').read()

CARD = '''ACCENTS = [(0, 122, 120), (86, 66, 190), (214, 92, 40), (30, 100, 200)]
INK = (16, 28, 52)
COUNT = [0]

def card(head, title, pic=None, source=''):
    accent = ACCENTS[COUNT[0] % 4]
    COUNT[0] += 1
    im = Image.new('RGBA', (W, H))
    g = ImageDraw.Draw(im)
    g.rounded_rectangle((60, 150, 1020, 300), 40, fill=INK)
    write(g, 225, head, 62)
    g.rounded_rectangle((440, 318, 640, 334), 8, fill=accent)
    top = 560
    if pic:
        mask = Image.new('L', (940, 780), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, 939, 779), 48, fill=255)
        im.paste(ImageOps.fit(pic, (940, 780)), (70, 380), mask)
        top = 1210
    lines = wrap(title, 56)[:5]
    bottom = top + len(lines) * 104 + 60
    g.rounded_rectangle((60, top, 1020, bottom), 36, fill=(255, 255, 255, 255))
    g.rounded_rectangle((990, top + 36, 1006, bottom - 36), 8, fill=accent)
    for k, l in enumerate(lines):
        write(g, top + 82 + k * 104, l, 56, INK)
    if source:
        write(g, 1830, 'المصدر: ' + source, 34, accent)
    im.info.update(head=head, text=title)
    return im

'''

SPEAK = '''def speak(text, path):
    key = os.environ.get('ELEVEN_KEY', '').strip()
    done = False
    if key:
        try:
            req = urllib.request.Request('https://api.elevenlabs.io/v1/voices', headers={'xi-api-key': key})
            voice = os.environ.get('ELEVEN_VOICE', '').strip() or [v for v in json.load(urllib.request.urlopen(req, timeout=60))['voices'] if v.get('category') == 'premade'][0]['voice_id']
            req = urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/' + voice,
                data=json.dumps({'text': text, 'model_id': 'eleven_multilingual_v2'}).encode(),
                headers={'xi-api-key': key, 'Content-Type': 'application/json'})
            with open(path, 'wb') as f:
                f.write(urllib.request.urlopen(req, timeout=120).read())
            done = True
        except Exception as ex:
            print('ElevenLabs', ex)
    if not done:
        subprocess.run(['edge-tts', '--voice', VOICE, f'--rate={RATE}', '--text', text, '--write-media', path], check=True)
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path]))

'''

def rep(old, new):
    global code
    assert old in code, old
    code = code.replace(old, new, 1)

a, b = code.index('def speak('), code.index('intro = card(')
code = code[:a] + SPEAK + code[b:]
rep('exec(code)\n', "a, b = code.index('def card('), code.index('def take(')\ncode = code[:a] + CARD + code[b:]\nexec(code)\n")
a = code.index('base = Image.composite(')
b = code.index('p = subprocess.Popen', a)
code = code[:a] + "base = Image.new('RGB', (W, H), (236, 239, 245))\n" + code[b:]
exec(compile(code, 'mo9dem.py', 'exec'), {'__name__': '__main__', 'CARD': CARD})
