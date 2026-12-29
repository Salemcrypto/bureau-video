# chaque info a sa vraie photo en mouvement, plus de sources, pas de repetition
r = open('robot.py', encoding='utf-8').read()

def rep(old, new):
    global r
    assert old in r, old
    r = r.replace(old, new, 1)

rep('def items(url):', """LINKS = {}

def big_photo(link):
    # la grande photo de l'article lui-meme
    try:
        real = urllib.parse.parse_qs(urllib.parse.urlparse(link).query).get('url', [link])[0]
        page = get(real).decode('utf-8', 'ignore')
        tag = next(t for t in re.findall(r'<meta[^>]+>', page) if 'og:image' in t)
        return html.unescape(re.search(r'content=.([^"\\']+)', tag).group(1))
    except Exception as ex:
        print('og:image', type(ex).__name__)
        return ''

def items(url):""")
rep("        yield val('title')", "        LINKS[val('title')] = val('link')\n        yield val('title')")
rep('            pic = picture(image)\n            if need_photo and not pic:', """            pic = None
            if 'bing.com' in url:
                pic = picture(big_photo(LINKS.get(title, '')))
            pic = pic or picture(image)
            if not pic or min(pic.size) < 250:""")
rep('USED = []\n', "if os.path.exists('flash_seen.json'):\n    OLD += json.load(open('flash_seen.json', encoding='utf-8'))\nUSED = []\n")
rep("cards += take('الطبيعة والمناخ'", "cards += section('عاجل في تونس', 'تونس عاجل قرار جديد', 3, 'تونس')\ncards += take('الطبيعة والمناخ'")
rep('for old_ok in (False, True):', 'for old_ok in (False,):')
rep("(('rss.xml', 'أخبار منوعة'),", "(('https://www.france24.com/ar/rss', 'من العالم'), ('rss.xml', 'أخبار منوعة'),")
rep('take(head, BBC + feed,', "take(head, feed if feed.startswith('http') else BBC + feed,")
rep("os.makedirs('site'", "json.dump((USED + OLD)[:400], open('flash_seen.json', 'w', encoding='utf-8'), ensure_ascii=False)\nos.makedirs('site'")
# la coupe faite par mo9dem doit garder la sauvegarde
open('robot.py', 'w', encoding='utf-8').write(r)
exec(compile(open('harak.py', encoding='utf-8').read(), 'harak.py', 'exec'), {'__name__': '__main__'})
