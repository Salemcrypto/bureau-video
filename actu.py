# final.py + actualites avec leur photo (Bing News), titre seul si pas de photo
code = open('final.py', encoding='utf-8').read()

PHOTO = '''BING = {'اقتصاد تونس': 'تونس اقتصاد', 'مشاريع تونسية': 'تونس مشروع', 'الصين واليابان وتونس': 'تونس الصين استثمار'}

def tunisia(head, query, words, maximum):
    cards = []
    try:
        url = 'https://www.bing.com/news/search?format=rss&setlang=ar&q=' + urllib.parse.quote(BING[head])
        for item in E.fromstring(get(url)).iter('item'):
            f = {c.tag.split('}')[-1]: clean(c.text) for c in item}
            title, src = f.get('title', ''), f.get('Image', '')
            text = title + ' ' + f.get('description', '')
            if not src or not arabic(title) or known(title) or re.search(BAD, title):
                continue
            if not re.search('تونس', text) or not re.search(words, text):
                continue
            try:
                sep = '&' if '?' in src else '?'
                pic = Image.open(io.BytesIO(get(src.replace('http://', 'https://') + sep + 'w=880&h=760&c=14'))).convert('RGB')
            except Exception as ex:
                print(src, ex)
                continue
            if min(pic.size) < 200:
                continue
            USED.append(title)
            im, g = layer(head)
            box(g, (70, 370, 1010, 1190))
            im.paste(ImageOps.fit(pic, (880, 760)), (100, 400))
            caption(g, 1260, title)
            write(g, 1800, 'المصدر: ' + f.get('Source', 'Bing News'), 34, GOLD)
            cards.append(im)
            if len(cards) == maximum:
                break
    except Exception as ex:
        print('bing', head, ex)
    print(head, 'avec photo :', len(cards))
    return cards + titles_only(head, query, words, maximum - len(cards))

def titles_only(head, query, words, maximum):'''

old = 'def tunisia(head, query, words, maximum):'
assert old in code
exec(compile(code.replace(old, PHOTO, 1), 'final.py', 'exec'), {'__name__': '__main__'})
