# Crawl ACM/IEEE proceedings metadata via Crossref (title, authors, abstract, doi link).
# usage: crossref-crawler.py -p fse -y 2026 --container "Proceedings of the ACM on Software Engineering" --issue FSE [--prefix 10.1145] [--from 2026-01-01] [--until ...] [--exact-container]
import argparse, json, re, html, time, requests

def clean_abs(a):
    if not a:
        return ''
    a = re.sub(r'<jats:title>.*?</jats:title>', '', a, flags=re.S)
    a = re.sub(r'<[^>]+>', ' ', a)
    return re.sub(r'\s+', ' ', html.unescape(a)).strip()

def main(a):
    flt = [f'from-pub-date:{a.from_date}', 'type:' + a.type]
    if a.until: flt.append(f'until-pub-date:{a.until}')
    if a.prefix: flt.append(f'prefix:{a.prefix}')
    if a.container and not a.exact_container: flt.append('container-title:' + a.container)
    cursor, items = '*', []
    while True:
        r = requests.get('https://api.crossref.org/works', params={'filter': ','.join(flt), 'rows': 500, 'cursor': cursor,
            'select': 'DOI,title,author,abstract,issue,container-title,issued'}, timeout=60)
        r.raise_for_status()
        m = r.json()['message']
        if not m['items']: break
        items += m['items']; cursor = m['next-cursor']; time.sleep(0.5)
    out, seen = [], set()
    for i in items:
        if a.issue and i.get('issue') != a.issue: continue
        if a.container_exact and (i.get('container-title') or [''])[0] != a.container_exact: continue
        if a.title_exclude and re.search(a.title_exclude, (i.get('title') or [''])[0]): continue
        doi = i['DOI']
        if doi in seen or not i.get('title'): continue
        seen.add(doi)
        au = ' and '.join(f"{x.get('family','')}, {x.get('given','')}".strip(', ') for x in i.get('author', []))
        out.append({'title': html.unescape(re.sub(r'<[^>]+>', '', i['title'][0])).strip(), 'author': au or 'No author info',
                    'abstract': clean_abs(i.get('abstract')) or 'No abstract', 'year': a.year, 'publication': a.publication,
                    'link': 'https://doi.org/' + doi, 'comment': ''})
    json.dump(out, open(f'{a.publication}-{a.year}.json' if not a.out else a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(len(out), 'papers; no abstract:', sum(o['abstract'] == 'No abstract' for o in out))

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('-p', '--publication', required=True); p.add_argument('-y', '--year', required=True)
    p.add_argument('--container'); p.add_argument('--container-exact'); p.add_argument('--exact-container', action='store_true')
    p.add_argument('--issue'); p.add_argument('--prefix'); p.add_argument('--from', dest='from_date', default='2025-01-01')
    p.add_argument('--until'); p.add_argument('--type', default='journal-article'); p.add_argument('--title-exclude'); p.add_argument('--out')
    main(p.parse_args())
