"""Aplica correcoes/patch-textos.json ao dados/cartas-db.json (verifica o valor atual)."""
import json, sys
db_p, patch_p = sys.argv[1], sys.argv[2]
d = json.load(open(db_p))
patch = json.load(open(patch_p))
por_id = {c['id']: c for c in d['cartas']}
ok = falhas = 0
for m in patch:
    c = por_id.get(m['id'])
    if c is None or c.get(m['campo']) != m['de']:
        print(f"FALHA {m['id']} {m['campo']}: valor atual diverge"); falhas += 1; continue
    c[m['campo']] = m['para']; ok += 1
json.dump(d, open(db_p, 'w'), ensure_ascii=False, indent=2)
print(f"patch aplicado: {ok} ok, {falhas} falhas")
