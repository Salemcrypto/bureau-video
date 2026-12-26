import glob, os, datetime as dt
from zoneinfo import ZoneInfo

video = os.path.basename(sorted(glob.glob('site/*.mp4'))[-1])
now = dt.datetime.now(ZoneInfo('Africa/Tunis')).strftime('%d/%m/%Y %H:%M')
page = '''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>مكتب الفيديو</title><style>
body{margin:0;background:#0f1420;color:#eef0f5;font-family:system-ui,sans-serif}
main{max-width:420px;margin:auto;padding:16px;text-align:center}
video{width:100%;border-radius:16px;background:#000}
.b{display:block;box-sizing:border-box;width:100%;margin:10px 0;padding:14px;border:0;border-radius:12px;background:#ffc43c;color:#111;font:bold 17px system-ui;text-decoration:none}
.s{background:#1d2638;color:#eef0f5}small{color:#a3abbb}
</style></head><body><main>
<h1>🎬 مكتب الفيديو</h1><small>آخر تحديث: DATE (توقيت تونس)</small>
<p><video src="VIDEO" controls playsinline></video></p>
<a class="b" href="VIDEO" download>⬇️ تحميل الفيديو</a>
<button class="b s" id="c">📋 انسخ وصف تيك توك</button>
<a class="b s" href="https://www.tiktok.com/" target="_blank" rel="noopener">فتح تيك توك</a>
<small>شوف الفيديو وثبّت من الأخبار قبل النشر.</small>
</main><script>
document.getElementById('c').onclick=async e=>{
const t='أخبار اليوم في تونس 🇹🇳 شنوّة رأيك؟ #تونس #أخبار_تونس';
try{await navigator.clipboard.writeText(t);e.target.textContent='✅ تنسخ'}catch(x){e.target.textContent=t}};
</script></body></html>'''
with open('site/index.html', 'w', encoding='utf-8') as f:
    f.write(page.replace('DATE', now).replace('VIDEO', video))
