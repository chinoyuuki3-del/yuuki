import json,zipfile,hashlib,sys,copy
from pathlib import Path

BASE='https://raw.githubusercontent.com/chinoyuuki3-del/yuuki/main/turbowarp-project56/'
BUTTON='アップデート'

def build(source, destination, version):
    assert 1 <= version <= 999999
    with zipfile.ZipFile(source) as z:
        data=json.loads(z.read('project.json'))
        assets={n:z.read(n) for n in z.namelist() if n!='project.json'}
    # Replace only our updater, retaining all original sprites and resources.
    data['targets']=[t for t in data['targets'] if t['name']!=BUTTON]
    stage=data['targets'][0]
    for ext in ['fetch','files']:
        if ext not in data.setdefault('extensions',[]): data['extensions'].append(ext)
        data.setdefault('extensionURLs',{})[ext]=f'https://extensions.turbowarp.org/{ext}.js'
    broadcast_id='p56-update-check-broadcast'
    stage.setdefault('broadcasts',{})[broadcast_id]='P56 更新を確認'
    vars={k:[n,v] for k,n,v in [('p56-current','現在の版',version),('p56-latest','最新の版',''),('p56-busy','更新処理中',0),('p56-download','ダウンロード要求',0)]}
    B={}; serial=0
    def blk(op,inputs=None,fields=None,top=False,x=0,y=0):
        nonlocal serial
        serial+=1; id=f'p56-{serial}'
        B[id]={'opcode':op,'next':None,'parent':None,'inputs':inputs or {},'fields':fields or {},'shadow':False,'topLevel':top}
        if top: B[id].update(x=x,y=y)
        return id
    def lit(x): return [1,[4,str(x)]] if isinstance(x,(int,float)) else [1,[10,str(x)]]
    def val(x): return [3,x,[10,'']] if isinstance(x,str) and x in B else lit(x)
    def reporter(op,**inputs):
        id=blk(op,{k:val(v) for k,v in inputs.items()})
        for v in inputs.values():
            if isinstance(v,str) and v in B: B[v]['parent']=id
        return id
    def var(k): return blk('data_variable',fields={'VARIABLE':[vars[k][0],k]})
    def setvar(k,v):
        id=blk('data_setvariableto',{'VALUE':val(v)},{'VARIABLE':[vars[k][0],k]})
        if isinstance(v,str) and v in B: B[v]['parent']=id
        return id
    def round_(x): return reporter('operator_round',NUM=x)
    def eq(a,b): return reporter('operator_equals',OPERAND1=a,OPERAND2=b)
    def gt(a,b): return reporter('operator_gt',OPERAND1=a,OPERAND2=b)
    def lt(a,b): return reporter('operator_lt',OPERAND1=a,OPERAND2=b)
    def and_(a,b):
        id=blk('operator_and',{'OPERAND1':[2,a],'OPERAND2':[2,b]}); B[a]['parent']=id; B[b]['parent']=id; return id
    def join(a,b): return reporter('operator_join',STRING1=a,STRING2=b)
    def chain(*ids):
        for a,b in zip(ids,ids[1:]): B[a]['next']=b; B[b]['parent']=a
        return ids[0]
    def say(message,seconds=2):
        id=blk('looks_sayforsecs',{'MESSAGE':val(message),'SECS':lit(seconds)})
        if isinstance(message,str) and message in B: B[message]['parent']=id
        return id
    def branch(condition,yes,no=None):
        i=blk('control_if_else' if no else 'control_if',{'CONDITION':[2,condition],'SUBSTACK':[2,yes]})
        for c in (condition,yes): B[c]['parent']=i
        if no: B[i]['inputs']['SUBSTACK2']=[2,no]; B[no]['parent']=i
        return i
    def broadcast(): return blk('event_broadcast',{'BROADCAST_INPUT':[1,[11,'P56 更新を確認',broadcast_id]]})
    chain(blk('event_whenflagclicked',top=True,x=20,y=20),setvar('p56-current',version),setvar('p56-busy',0),setvar('p56-latest',''),setvar('p56-download',0),broadcast())
    chain(blk('event_whenthisspriteclicked',top=True,x=370,y=20),branch(eq(var('p56-busy'),0),chain(setvar('p56-download',1),broadcast())))
    chain(blk('event_whenkeypressed',fields={'KEY_OPTION':['u',None]},top=True,x=370,y=140),branch(eq(var('p56-busy'),0),chain(setvar('p56-download',1),broadcast())))
    # URL is always built from a positive integer, never accepted from the network.
    filename=join(join('project-',var('p56-latest')),'.sb3')
    download_url=join(BASE+'releases/',filename)
    download_name=join(join('project-',var('p56-latest')),'.sb3')
    dl=blk('files_downloadURL',{'url':val(download_url),'file':val(download_name)})
    B[download_url]['parent']=dl; B[download_name]['parent']=dl
    download=chain(say(join('新しいバージョン: ',var('p56-latest')),1),dl,say('保存画面を確認してね！',3))
    newer=branch(gt(var('p56-latest'),var('p56-current')),branch(eq(var('p56-download'),1),download,say(join(join('新版 v',var('p56-latest')),'  が利用できます。UPDATEを押して保存。'),4)),say('最新版を使っています！',2))
    valid=and_(and_(gt(var('p56-latest'),0),lt(var('p56-latest'),1000000)),eq(var('p56-latest'),round_(var('p56-latest'))))
    check=branch(valid,chain(setvar('p56-latest',round_(var('p56-latest'))),newer),say('更新情報を取得できません。Uキーで再試行。',3))
    fetch=reporter('fetch_get',URL=BASE+'version.txt')
    # Keep the first status brief. An in-progress request cannot be duplicated.
    action=chain(setvar('p56-busy',1),say('アップデートを確認中…',0.2),setvar('p56-latest',fetch),check,setvar('p56-download',0),setvar('p56-busy',0))
    chain(blk('event_whenbroadcastreceived',fields={'BROADCAST_OPTION':['P56 更新を確認',broadcast_id]},top=True,x=20,y=270),branch(eq(var('p56-busy'),0),action))
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="132" height="32" viewBox="0 0 132 32"><rect x="1" y="1" width="130" height="30" rx="9" fill="#123b60" stroke="#7ce6ff" stroke-width="2"/><path d="M17 7a8 8 0 1 1-7 5M7 7v6h6" stroke="#7ce6ff" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/><text x="32" y="20" font-family="sans-serif" font-size="12" font-weight="bold" fill="#fff">UPDATE v{version}</text></svg>'''.encode()
    md5=hashlib.md5(svg).hexdigest(); assets[md5+'.svg']=svg
    sprite={'isStage':False,'name':BUTTON,'variables':vars,'lists':{},'broadcasts':{},'blocks':B,'comments':{},'currentCostume':0,'costumes':[{'assetId':md5,'name':'UPDATE','bitmapResolution':1,'md5ext':md5+'.svg','dataFormat':'svg','rotationCenterX':66,'rotationCenterY':16}],'sounds':[],'volume':100,'layerOrder':max(t.get('layerOrder',0) for t in data['targets'])+1,'visible':True,'x':166,'y':110,'size':100,'direction':90,'draggable':False,'rotationStyle':'all around'}
    data['targets'].append(sprite)
    # Remove the unused original demo fetch reporter, if still present and standalone.
    for t in data['targets']:
        if t['name']=='Ball2':
            for id,b in list(t['blocks'].items()):
                if b.get('topLevel') and b.get('opcode')=='fetch_get' and b.get('inputs',{}).get('URL')==[1,[10,'https://extensions.turbowarp.org/hello.txt']]: del t['blocks'][id]
    # Validate graph references and parent pointers within the added sprite.
    for id,b in B.items():
        if b['next']: assert B[b['next']]['parent']==id
        for inp in b['inputs'].values():
            if len(inp)>1 and isinstance(inp[1],str): assert inp[1] in B and B[inp[1]]['parent']==id,(id,inp)
        if b['topLevel']: assert b['parent'] is None
        else: assert b['parent'] in B,(id,b)
    destination=Path(destination); destination.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('project.json',json.dumps(data,ensure_ascii=False,separators=(',',':')))
        for n,a in assets.items(): z.writestr(n,a)
    with zipfile.ZipFile(destination) as z: assert z.testzip() is None
    print('validated',destination, len(B),'updater blocks')

if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit('Usage: python build_project.py INPUT.sb3 OUTPUT.sb3 VERSION')
    build(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]))
