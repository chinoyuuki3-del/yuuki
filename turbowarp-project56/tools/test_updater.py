"""Offline test of the generated Scratch block graph using mocked Fetch and Files."""
import json,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def simulate(version, manifest, event="event_whenflagclicked", path=None):
    p=Path(path) if path else ROOT/'releases'/f'project-{version}.sb3'
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None
        d=json.loads(z.read('project.json'))
        for t in d['targets']:
            for asset in t['costumes']+t['sounds']:
                assert (asset.get('md5ext') or asset['assetId']+'.'+asset['dataFormat']) in z.namelist()
    t=next(t for t in d['targets'] if t['name']=='アップデート'); B=t['blocks']; V={k:v[1] for k,v in t['variables'].items()}; downloads=[]; messages=[]
    def num(x):
        try: return float(x)
        except (ValueError,TypeError): return 0
    def string(x): return str(int(x)) if isinstance(x,float) and x.is_integer() else str(x)
    def expr(i):
        b=B[i]; op=b['opcode']; I=b['inputs']; get=lambda k: inp(I[k]);
        if op=='data_variable': return V[b['fields']['VARIABLE'][1]]
        if op=='fetch_get': return manifest
        if op=='operator_round': return round(num(get('NUM')))
        if op=='operator_gt': return num(get('OPERAND1'))>num(get('OPERAND2'))
        if op=='operator_lt': return num(get('OPERAND1'))<num(get('OPERAND2'))
        if op=='operator_equals':
            a,b=get('OPERAND1'),get('OPERAND2')
            try:return float(a)==float(b)
            except (ValueError,TypeError): return string(a).casefold()==string(b).casefold()
        if op=='operator_and': return get('OPERAND1') and get('OPERAND2')
        if op=='operator_join': return string(get('STRING1'))+string(get('STRING2'))
        raise AssertionError(op)
    def inp(i):
        return expr(i[1]) if isinstance(i[1],str) else i[1][1]
    def run(i):
        while i:
            b=B[i]; op=b['opcode']; I=b['inputs']; get=lambda k:inp(I[k]);
            if op=='data_setvariableto': V[b['fields']['VARIABLE'][1]]=get('VALUE')
            elif op=='looks_sayforsecs': messages.append(get('MESSAGE'))
            elif op=='files_downloadURL': downloads.append((get('url'),get('file')))
            elif op in ('control_if','control_if_else'):
                if get('CONDITION'): run(I['SUBSTACK'][1])
                elif 'SUBSTACK2' in I: run(I['SUBSTACK2'][1])
            elif op=='event_broadcast': run(next(k for k,b in B.items() if b['opcode']=='event_whenbroadcastreceived'))
            elif not op.startswith('event_when'): raise AssertionError(op)
            i=b['next']
    run(next(k for k,b in B.items() if b['opcode']==event))
    return downloads,messages

if __name__=='__main__':
    import sys
    v=int(sys.argv[2]) if len(sys.argv)>2 else int((ROOT/'version.txt').read_text())
    f=sys.argv[1] if len(sys.argv)>1 else None
    base='https://raw.githubusercontent.com/chinoyuuki3-del/yuuki/main/turbowarp-project56/releases/'
    assert simulate(v,str(v+1),path=f)[0]==[]
    assert simulate(v,str(v),path=f)[0]==[]
    assert simulate(v,str(v-1),path=f)[0]==[]
    for event in ('event_whenthisspriteclicked','event_whenkeypressed'):
        assert simulate(v,str(v+1),event,path=f)[0]==[(base+f'project-{v+1}.sb3',f'project-{v+1}.sb3')]
        assert simulate(v,str(v),event,path=f)[0]==[]
        for invalid in ('','404: Not Found','https://example.com/x','2.1','-9','1000001'):
            assert not simulate(v,invalid,event,path=f)[0],invalid
    print('PASS: no startup download, intentional click and U download, same/older/invalid version rejected')
