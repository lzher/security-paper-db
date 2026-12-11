# Fill missing abstracts ("No abstract") in a paper JSON using OpenAlex (batch by DOI).
# usage: openalex-abstracts.py file.json
import sys, json, re, time, requests

def rebuild(idx):
    pos = {}
    for w, ps in idx.items():
        for p in ps: pos[p] = w
    return ' '.join(pos[i] for i in sorted(pos))

f = sys.argv[1]
d = json.load(open(f, encoding='utf-8'))
todo = {}
for x in d:
    m = re.search(r'doi\.org/(10\..+)$', x['link'])
    if x['abstract'] == 'No abstract' and m: todo[m.group(1).lower()] = x
dois = list(todo)
got = 0
for i in range(0, len(dois), 50):
    b = dois[i:i + 50]
    for _ in range(3):
        r = requests.get('https://api.openalex.org/works', params={'filter': 'doi:' + '|'.join('https://doi.org/' + x for x in b),
                         'select': 'doi,abstract_inverted_index', 'per_page': 50}, timeout=60)
        if r.status_code == 200: break
        time.sleep(3)
    else:
        print('failed batch', i, r.status_code); continue
    for w in r.json()['results']:
        if w.get('abstract_inverted_index'):
            k = w['doi'].replace('https://doi.org/', '').lower()
            if k in todo:
                todo[k]['abstract'] = rebuild(w['abstract_inverted_index']); got += 1
    time.sleep(0.5)
json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('filled', got, 'of', len(dois), '; still missing:', sum(x['abstract'] == 'No abstract' for x in d))
