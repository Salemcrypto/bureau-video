# video horaire : voix, photos des articles, beaucoup de sources, seulement du nouveau
r = open('robot.py', encoding='utf-8').read()

def rep(old, new):
    global r
    assert old in r, old
    r = r.replace(old, new, 1)

# rien de plus vieux que 36 heures
rep("        image = f['thumbnail']", """        try:
            age = dt.datetime.now(dt.timezone.utc) - email.utils.parsedate_to_datetime(val('pubDate'))
            if age > dt.timedelta(hours=36):
                continue
        except (TypeError, ValueError):
            pass
        image = f['thumbnail']""")
rep('import io, os,', 'import email.utils, io, os,')
# pas plus de 4 informations du meme journal
rep('            USED.append(title)', """            name = 'فرانس 24' if 'france24' in url else (source or default)
            if name != 'Bing News' and SOURCES.get(name, 0) >= 4:
                continue
            SOURCES[name] = SOURCES.get(name, 0) + 1
            USED.append(title)""")
rep('def same(a, b):', 'SOURCES = {}\n\ndef same(a, b):')
rep('out.append(card(head, title, pic, source or default))', 'out.append(card(head, title, pic, name))')
# davantage de sujets
rep("nature = '", """for head, q, must in (('عاجل', 'تونس اليوم', 'تونس'), ('من العالم', 'العالم عاجل اليوم', ''), ('رياضة', 'رياضة اليوم نتائج مباراة', 'مباراة|فوز|يفوز|الدوري|كأس|منتخب'),
                      ('تكنولوجيا', 'تكنولوجيا ذكاء اصطناعي', 'تكنولوجيا|الذكاء|تطبيق|هاتف'), ('صحة', 'صحة دراسة جديدة', 'صحة|دراسة|طبي|مرض')):
    cards += section(head, q, 1, must)
nature = '""")
open('robot.py', 'w', encoding='utf-8').write(r)
exec(compile(open('neo.py', encoding='utf-8').read(), 'neo.py', 'exec'), {'__name__': '__main__'})
