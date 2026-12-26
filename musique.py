import glob, subprocess

video = sorted(glob.glob('site/*.mp4'))[-1]
track = sorted(glob.glob('music*.mp3'))
if track:
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', video, '-stream_loop', '-1', '-i', track[0], '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-af', 'loudnorm=I=-16', '-ar', '44100', '-c:a', 'aac', '-shortest', 'out.mp4'], check=True)
    subprocess.run(['mv', 'out.mp4', video], check=True)
else:
    print('music.mp3 introuvable : video sans son')
