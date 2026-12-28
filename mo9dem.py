# Akhbar fi d9i9a : generique, presentateur qui lit les titres, volets entre les sujets
import os, json, math, random, subprocess, wave, array

VOICE, RATE = 'ar-SA-HamedNeural', '-4%'   # autres : ar-EG-SalmaNeural, ar-JO-SanaNeural, ar-TN-ReemNeural

code = open('robot.py', encoding='utf-8').read()
code = code[:code.index("os.makedirs('site'")]
for old, new in (('TOTAL = 1080, 1920, 30, 10', 'TOTAL = 1080, 1920, 30, 13'),
                 ('    return im\n\ndef take(', "    im.info.update(head=head, text=title)\n    return im\n\ndef take(")):
    assert old in code, old
    code = code.replace(old, new)
exec(code)

def speak(text, path):
    subprocess.run(['edge-tts', '--voice', VOICE, f'--rate={RATE}', '--text', text, '--write-media', path], check=True)
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path]))

intro = card('أخبار في دقيقة', 'أهم العناوين الآن')
verse_card, news = cards[-1], cards[:-1]
links = ['', 'وفي خبر آخر،', 'وننتقل إلى', 'ومن جهة أخرى،']
plan, total, last = [], 0, None
for i, im in enumerate([intro] + news):
    head, title = im.info['head'], im.info['text']
    if i == 0:
        text = 'مرحبا بكم في أخبار في دقيقة. إليكم أهم العناوين.'
    elif head != last:
        text = f'{links[i % 4]} {head}. {title}.'
    else:
        text = f'{title}.'
    last = head
    sec = max(4, math.ceil(speak(text, f'v{i}.mp3') + .7))
    if total + sec > 105:
        break
    plan.append((im, sec, f'v{i}.mp3'))
    total += sec
bye = 'كانت هذه أخبار في دقيقة. تابعونا وفعلوا الإشعارات.'
plan.append((verse_card, 4, None))
total += 4

base = Image.composite(Image.new('RGB', (W, H), (78, 14, 34)), Image.new('RGB', (W, H), (10, 17, 32)),
                       Image.linear_gradient('L').rotate(90).resize((W, H)))
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30',
    '-i', '-', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', 'news.mp4'], stdin=subprocess.PIPE)
for im, sec, _ in plan:
    for k in range(sec * 30):
        f = base.copy()
        f.paste(im, (0, int((1 - min(1, k / 14)) ** 3 * 500)), im)
        p.stdin.write(f.tobytes())
p.stdin.close()
assert p.wait() == 0, 'ffmpeg'

band = Image.new('RGBA', (2000, H))
g = ImageDraw.Draw(band)
for x, w, c in ((0, 420, RED), (440, 130, GOLD), (590, 620, (70, 12, 30)), (1230, 60, GOLD)):
    g.polygon([(x + 500, 0), (x + 500 + w, 0), (x + w, H), (x, H)], fill=c + (255,))
band.save('band.png')

def length(path):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path]))

start = length('gen_debut.mp4')
cuts, voices, t = [start], [], start
for im, sec, voice in plan:
    if voice:
        voices.append((voice, int((t + .35) * 1000)))
    t += sec
    cuts.append(t)
end = t + length('gen_fin.mp4')
speak(bye, 'bye.mp3')
voices.append(('bye.mp3', int((t + .3) * 1000)))
cuts.remove(t - 4)   # pas de volet bruyant avant le verset

R = 22050
data = array.array('h', [0]) * int(end * R)
for c in cuts:
    for k in range(int(.5 * R)):
        j = int((c - .25) * R) + k
        data[j] = int(random.uniform(-1, 1) * 5000 * math.sin(math.pi * k / (.5 * R)) ** 2)
with wave.open('sfx.wav', 'wb') as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(R)
    w.writeframes(data.tobytes())

x = '-2000'
for c in cuts:
    x = f'if(between(t,{c - .25:.2f},{c + .25:.2f}),-2000+3080*(t-{c - .25:.2f})/0.5,{x})'
norm = 'scale=1080:1920,fps=30,format=yuv420p,setsar=1'
inputs = ['-i', 'gen_debut.mp4', '-i', 'news.mp4', '-i', 'gen_fin.mp4', '-loop', '1', '-i', 'band.png', '-i', 'sfx.wav', '-stream_loop', '-1', '-i', 'music.mp3']
graph = (f'[0:v]{norm}[a];[1:v]{norm}[b];[2:v]{norm}[c];[a][b][c]concat=n=3:v=1:a=0[j];'
         f"[j][3:v]overlay=x='{x}':y=0:eval=frame:shortest=1[v];[5:a]loudnorm=I=-16,volume=0.18[m];")
mix = '[4:a][m]'
for k, (path, ms) in enumerate(voices):
    inputs += ['-i', path]
    graph += f'[{6 + k}:a]loudnorm=I=-15,adelay={ms}:all=1[v{k}];'
    mix += f'[v{k}]'
graph += f'{mix}amix=inputs={2 + len(voices)}:normalize=0:duration=longest,alimiter=limit=0.95,apad[au]'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *inputs, '-filter_complex', graph, '-map', '[v]', '-map', '[au]', '-t', f'{end:.2f}', '-ar', '44100',
    '-c:v', 'libx264', '-crf', '26', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-movflags', '+faststart', 'akhbar.mp4'], check=True)
print('duree', round(end))
