import glob, os, datetime as dt
from zoneinfo import ZoneInfo

video = os.path.basename(sorted(glob.glob('site/*.mp4'))[-1])
now = dt.datetime.now(ZoneInfo('Africa/Tunis')).strftime('%d/%m %H:%M')
team = [('👔', 'المديرة'), ('🕵️', 'الصحفي'), ('🎬', 'المونتير'), ('🎵', 'الموسيقي'), ('🎨', 'المصمم'), ('📤', 'الناشر')]
cards = ''.join(f'<div class="c" style="animation-delay:{k/6}s"><i>{i}</i>{n}<b>✓</b></div>' for k, (i, n) in enumerate(team))
page = '''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#140b2e"><title>شركة الفيديو</title><style>
body{margin:0;min-height:100vh;background:linear-gradient(160deg,#140b2e,#0b2447 55%,#06302b);color:#fff;font-family:system-ui,sans-serif}
main{max-width:420px;margin:auto;padding:18px;text-align:center}
h1{margin:6px 0;font-size:34px;background:linear-gradient(90deg,#ffd54a,#ff5fa2,#4ae3ff);-webkit-background-clip:text;color:transparent}
.live{display:inline-block;padding:4px 14px;border-radius:99px;background:#ffffff18;font-size:13px}
.g{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:18px 0}
.c{background:#ffffff14;border:1px solid #ffffff2b;border-radius:18px;padding:12px 4px;animation:up .6s both}
.c i{display:block;font-size:30px;font-style:normal}.c b{display:block;color:#4dffa6}
@keyframes up{from{opacity:0;transform:translateY(20px)}}
video{width:100%;border-radius:22px;background:#000;box-shadow:0 0 40px #4ae3ff55}
.b{display:block;box-sizing:border-box;width:100%;margin:12px 0;padding:15px;border:0;border-radius:16px;font:bold 17px system-ui;text-decoration:none;color:#140b2e;background:linear-gradient(90deg,#ffd54a,#ff8a5f)}
.s{background:linear-gradient(90deg,#4ae3ff,#4dffa6)}small{color:#b9c2dd}
</style></head><body><main>
<h1>شركة الفيديو ⚽</h1><span class="live">🟢 آخر خدمة: DATE</span>
<div class="g">CARDS</div>
<video src="VIDEO" controls playsinline></video>
<a class="b" href="VIDEO" download>⬇️ تحميل الفيديو</a>
<button class="b s" id="c">📋 انسخ وصف تيك توك</button>
<small>المدير العام إنتَ: شوف وثبّت قبل النشر.</small>
</main><script>
document.getElementById('c').onclick=async e=>{
const t='أخبار الرياضة 🇹🇳⚽ شنوّة رأيك؟ #رياضة #كرة_تونسية';
try{await navigator.clipboard.writeText(t);e.target.textContent='✅ تنسخ'}catch(x){e.target.textContent=t}};
</script></body></html>'''
with open('site/index.html', 'w', encoding='utf-8') as f:
    f.write(page.replace('CARDS', cards).replace('DATE', now).replace('VIDEO', video))
