# Fallback abstract fill for "No abstract" items: Semantic Scholar (DOI batch) -> arXiv (title search) -> OpenAlex (title search).
# usage: fallback-abstracts.py file.json
import sys, json, re, time, requests

def norm(s): return re.sub(r'[^a-z0-9]', '', s.lower())

f = sys.argv[1]
d = json.load(open(f, encoding='utf-8'))
miss = [x for x in d if x['abstract'] == 'No abstract']
stat = {'s2': 0, 'arxiv': 0, 'oa': 0}

# 1) Semantic Scholar batch by DOI
ids = []
for x in miss:
    m = re.search(r'doi\.org/(10\..+)$', x['link'])
    ids.append('DOI:' + m.group(1) if m else None)
valid = [(x, i) for x, i in zip(miss, ids) if i]
for k in range(0, len(valid), 100):
    b = valid[k:k + 100]
    for _ in range(4):
        r = requests.post('https://api.semanticscholar.org/graph/v1/paper/batch?fields=abstract', json={'ids': [i for _, i in b]}, timeout=60)
        if r.status_code == 200: break
        time.sleep(5)
    else:
        print('s2 failed', r.status_code); continue
    for (x, _), res in zip(b, r.json()):
        if res and res.get('abstract'):
            x['abstract'] = res['abstract'].strip(); stat['s2'] += 1

# 2) arXiv + 3) OpenAlex by title
for x in [x for x in d if x['abstract'] == 'No abstract']:
    t = x['title']
    try:
        r = requests.get('http://export.arxiv.org/api/query', params={'search_query': 'ti:"%s"' % re.sub(r'[^\w\s]', ' ', t), 'max_results': 3}, timeout=40)
        for e in re.findall(r'<entry>(.*?)</entry>', r.text, re.S):
            et = re.search(r'<title>(.*?)</title>', e, re.S).group(1)
            if norm(et) == norm(t):
                x['abstract'] = re.sub(r'\s+', ' ', re.search(r'<summary>(.*?)</summary>', e, re.S).group(1)).strip(); stat['arxiv'] += 1; break
    except Exception as ex:
        print('arxiv err', ex)
    time.sleep(3)
    if x['abstract'] != 'No abstract': continue
    try:
        r = requests.get('https://api.openalex.org/works', params={'search': t, 'per_page': 3, 'select': 'title,abstract_inverted_index'}, timeout=40)
        for w in r.json().get('results', []):
            if w.get('abstract_inverted_index') and norm(w['title'] or '') == norm(t):
                pos = {p: wd for wd, ps in w['abstract_inverted_index'].items() for p in ps}
                x['abstract'] = ' '.join(pos[i] for i in sorted(pos)); stat['oa'] += 1; break
    except Exception as ex:
        print('oa err', ex)
    time.sleep(0.5)

json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(f, stat, 'still missing:', sum(x['abstract'] == 'No abstract' for x in d))
