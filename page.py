
import glob, os, datetime as dt
from zoneinfo import ZoneInfo

video = os.path.basename(sorted(glob.glob('site/*.mp4'))[-1])
now = dt.datetime.now(ZoneInfo('Africa/Tunis')).strftime('%d/%m %H:%M')
team = [('👔', 'المدير', 'وزّع الخدمة'), ('🕵️', 'الصحفي', 'جمع الأخبار'), ('🛡️', 'الرقيب', 'فلتر العناوين'),
        ('📸', 'المصوّر', 'جاب التصاور'), ('🎬', 'المونتير', 'ركّب الفيديو'), ('🎵', 'الموسيقي', 'زاد الموسيقى'),
        ('📤', 'الناشر', 'حدّث الصفحة')]
cards = ''.join(f'<div class="c"><i>{i}</i><b>{n}</b><small>{t}</small><em>✅</em></div>' for i, n, t in team)
page = '''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>شركة الفيديو</title><style>
body{margin:0;background:#0f1420;color:#eef0f5;font-family:system-ui,sans-serif}
main{max-width:420px;margin:auto;padding:16px;text-align:center}
.g{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.c{background:#1d2638;border:1px solid #2f8f5f;border-radius:14px;padding:10px}
.c:first-child{grid-column:1/-1}.c i{display:block;font-size:30px;font-style:normal}
.c b,.c small{display:block}small{color:#a3abbb}em{font-style:normal}
video{width:100%;border-radius:16px;background:#000}
.b{display:block;box-sizing:border-box;width:100%;margin:10px 0;padding:14px;border:0;border-radius:12px;background:#ffc43c;color:#111;font:bold 17px system-ui;text-decoration:none}
</style></head><body><main>
<h1>🏢 شركة الفيديو</h1><small>آخر خدمة: DATE</small>
<h2>الفريق</h2><div class="g">CARDS</div>
<h2>الفيديو</h2><video src="VIDEO" controls playsinline></video>
<a class="b" href="VIDEO" download>⬇️ تحميل الفيديو</a>
<button class="b" id="c">📋 انسخ وصف تيك توك</button>
<small>المدير العام إنتَ: شوف وثبّت قبل النشر.</small>
</main><script>
document.getElementById('c').onclick=async e=>{
const t='أخبار الرياضة 🇹🇳⚽ شنوّة رأيك؟ #رياضة #كرة_تونسية';
try{await navigator.clipboard.writeText(t);e.target.textContent='✅ تنسخ'}catch(x){e.target.textContent=t}};
</script></body></html>'''
with open('site/index.html', 'w', encoding='utf-8') as f:
    f.write(page.replace('CARDS', cards).replace('DATE', now).replace('VIDEO', video))
