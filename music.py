import array, glob, math, random, subprocess, wave

R = 22050
video = sorted(glob.glob('site/*.mp4'))[-1]
sec = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', video]))
root = random.choice([196, 220, 247, 262, 294])
chords = random.choice([[0, 5, 7, 5], [0, 7, 9, 5], [0, 9, 5, 7], [0, 3, 8, 10]])
third = 3 if chords[1] == 3 else 4
beat = 60 / random.randint(88, 112)
pattern = random.sample([0, third, 7, 12], 4)

def tone(semi, t):
    return math.sin(2 * math.pi * root * 2 ** (semi / 12) * t)

data = array.array('h')
for n in range(int(sec * R)):
    t = n / R
    k = int(t / beat)
    c = chords[(k // 4) % 4]
    m = third if c in (0, 5, 7) else 7 - third
    pad = tone(c, t) + tone(c + m, t) + tone(c + 7, t)
    half = t % (beat / 2)
    note = tone(c + pattern[int(t / (beat / 2)) % 4] + 12, t) * math.exp(-6 * half)
    kick = math.sin(2 * math.pi * 60 * (t % beat)) * math.exp(-18 * (t % beat))
    fade = min(1, t, sec - t)
    data.append(int(32767 * 0.8 * fade * (0.08 * pad + 0.22 * note + 0.3 * kick)))

with wave.open('music.wav', 'wb') as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(R)
    w.writeframes(data.tobytes())
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', video, '-i', 'music.wav', '-map', '0:v', '-map', '1:a',
                '-c:v', 'copy', '-c:a', 'aac', '-shortest', 'out.mp4'], check=True)
subprocess.run(['mv', 'out.mp4', video], check=True)
