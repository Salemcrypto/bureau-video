# meme style que style.py : 1 info mondiale, le reste economie et projets en Tunisie
code = open('style.py', encoding='utf-8').read()
a, b = code.index('tn = safe('), code.index('scenes = [(big(')
body = '''
seen = set()

def tunisia(head, query, words, maximum):
    cards = []
    for title in headlines(query, ['تونس|التونسي|الدينار|ولاية', words], 15):
        if title not in seen and len(cards) < maximum:
            seen.add(title)
            im, g = layer(head)
            box(g, (60, 620, 1020, 1330))
            caption(g, 780, title, 60)
            cards.append((im, 6))
    return cards

ECO = 'اقتصاد|الدينار|البنك|استثمار|تصدير|صادرات|أسعار|تضخم|المالية|مؤسس|فلاح|سياح|الفسفاط|الطاقة'
PRO = 'مشروع|مشاريع|استثمار|إنجاز|أشغال|تدشين|محطة|مصنع|الطريق|الميناء|المطار'
body = [(c, 6) for c in safe(photo_news, 'https://feeds.bbci.co.uk/arabic/rss.xml', 'خبر من العالم', 1)]
body += safe(tunisia, 'اقتصاد تونس', 'تونس اقتصاد OR الدينار OR الاستثمار', ECO, 3)
body += safe(tunisia, 'مشاريع تونسية', 'تونس مشروع OR مشاريع OR تدشين', PRO, 3)
assert body, 'aucune information'
'''
exec(compile(code[:a] + body + code[b:], 'style.py', 'exec'), {'__name__': '__main__'})
