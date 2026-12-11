import json, sys
nb = json.load(open(sys.argv[1]))
for i, c in enumerate(nb['cells']):
    print(f"##### cell {i} [{c['cell_type']}]")
    print(''.join(c['source']))
    for o in c.get('outputs', []):
        t = o.get('text') or o.get('data', {}).get('text/plain')
        if t: print("--out--\n" + ''.join(t)[:1500])
