from pathlib import Path
import json,sys
p=Path(__file__).resolve().parent
data=json.loads((p/'catalog.json').read_text(encoding='utf8'))
orig=data['rows'][:140]
from extra_ef import rows
add=rows()
if (p/'extra_npr.py').exists():
    from extra_npr import rows as npr
    add+=npr()
data['rows']=orig+add
for i,r in enumerate(data['rows'],1):
    assert int(r[0])==i,(i,r)
    if i>=141:
        assert len(r)>=10 and len(set(r[8].split('、')))==3,r
        assert len(set(r[5].split('+')))>=2,r
        assert len((f'FIELD {i}  '+r[3]+' · '+r[4]).encode())<=63,(i,r[3])
        r[6]='、'.join(data['modules'][int(v)-1][1] for v in r[5].split('+'))
        r[10:]=[24+(i-141)//8, 'NPR' if i>=205 else '扩展']
print('NEW',len(data['rows']),len(set(tuple(q[3:5]) for q in data['rows'])))
(p/'catalog.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
