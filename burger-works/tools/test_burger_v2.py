import zipfile,json,math
from pathlib import Path
p=json.loads(zipfile.ZipFile(Path(__file__).parent/'BURGER_WORKS_v2.sb3').read('project.json'))
T={t['name']:t for t in p['targets']}
V={k:v[1] for k,v in T['ステージ']['variables'].items()}
names={v[0]:k for k,v in T['ステージ']['variables'].items()}
downloads=[];messages=[];manifest='2'
def get(n):return V[names[n]]
def setv(n,v):V[names[n]]=v
def number(x):
 try:return float(x)
 except:return 0
def st(x):
 if isinstance(x,(float,int)) and float(x).is_integer():return str(int(x))
 return str(x)
def expr(a,b):
 i=a[1]
 if isinstance(i,list):return V[i[2]] if i[0]==12 else number(i[1]) if i[0] in (4,5,6,7,8) else i[1]
 q=b[i];op=q['opcode'];I=q['inputs'];e=lambda k:expr(I[k],b)
 if op=='fetch_get':return manifest
 if op=='operator_round':return round(number(e('NUM')))
 if op=='operator_not':return not e('OPERAND')
 if op=='operator_and':return e('OPERAND1') and e('OPERAND2')
 if op=='operator_join':return st(e('STRING1'))+st(e('STRING2'))
 if op=='operator_equals':return st(e('OPERAND1'))==st(e('OPERAND2')) or (str(e('OPERAND1')).strip() and str(e('OPERAND2')).strip() and all(str(x).replace('.','',1).isdigit() for x in [e('OPERAND1'),e('OPERAND2')]) and number(e('OPERAND1'))==number(e('OPERAND2')))
 if op in ['operator_lt','operator_gt']:
  x,y=number(e('OPERAND1')),number(e('OPERAND2'));return x<y if op.endswith('lt') else x>y
 x,y=number(e('NUM1')),number(e('NUM2'))
 return {'operator_add':lambda:x+y,'operator_subtract':lambda:x-y,'operator_multiply':lambda:x*y,'operator_divide':lambda:x/y}[op]()
def run(k,b):
 while k:
  q=b[k];op=q['opcode'];I=q['inputs'];e=lambda n:expr(I[n],b)
  if op.startswith('data_') and op in ['data_setvariableto','data_changevariableby']:
   i=q['fields']['VARIABLE'][1];val=e('VALUE');V[i]=val if op=='data_setvariableto' else number(V[i])+number(val)
  elif op.startswith('control_if'):
   branch='SUBSTACK' if e('CONDITION') else 'SUBSTACK2'
   if branch in I:run(I[branch][1],b)
  elif op=='control_forever':run(I['SUBSTACK'][1],b)
  elif op=='files_downloadURL':downloads.append((e('url'),e('file')))
  elif op=='looks_sayforsecs':messages.append(e('MESSAGE'))
  k=q['next']
def event(name,opcode,msg=None):
 b=T[name]['blocks'];h=next(v for v in b.values() if v['opcode']==opcode and (msg is None or v['fields']['BROADCAST_OPTION'][1]==msg));run(h['next'],b)
def click(name):event(name,'event_whenthisspriteclicked')
def produce():event('流れるバーガー','event_whenbroadcastreceived','start')
def tick():event('ステージ','event_whenbroadcastreceived','start')
event('ステージ','event_whenflagclicked')
assert get('材料')==30 and get('資金')==150
click('製造 +10')
assert get('製造待ち')==10
for _ in range(10):produce()
assert get('出荷数')==10 and get('材料')==20 and get('資金')==600 and get('注文残り')==15
click('レシピ切替')
assert get('レシピ')=='チーズ' and get('必要材料')==2 and get('販売価格')==65
click('製造 +1');produce()
assert get('資金')==665 and get('材料')==18
click('材料補充');assert get('材料')==38 and get('資金')==565
click('ターボ運転');assert get('ターボ残り')==10 and get('ターボ倍率')==2.5
for _ in range(10):tick()
assert get('ターボ残り')==0 and get('ターボ倍率')==1
click('停止・再開');click('製造 +1');produce()
assert get('出荷数')==11 and get('製造待ち')==1
click('停止・再開');produce();assert get('出荷数')==12
setv('資金',10000);click('設備タブ')
for name in ['自動化','高速化','高級化','倉庫拡張','自動補充','配送強化']:click(name)
assert get('自動化Lv')==1 and get('高速化Lv')==1 and get('高級化Lv')==1 and get('倉庫容量')==100 and get('補充Lv')==1 and get('配送Lv')==1 
assert get('販売価格')==80
setv('材料',5);before=get('資金');tick()
assert get('材料')==25 and get('資金')==before-100 and get('製造待ち')==1
click('工場タブ'); setv('出荷数',25);click('レシピ切替')
assert get('レシピ')=='特製' and get('必要材料')==3 and get('販売価格')==125
setv('材料',0);produce();assert get('製造待ち')==1
for manifest in ['3','2','1','0','-1','404: Not Found','2.5','', '1000001','https://example.com']:
 downloads.clear();event('アップデート','event_whenbroadcastreceived','start');assert not downloads,manifest
 click('アップデート')
 if manifest=='3':
  assert downloads==[('https://raw.githubusercontent.com/chinoyuuki3-del/yuuki/main/burger-works/releases/BURGER_WORKS_v3.sb3','BURGER_WORKS_v3.sb3')],downloads
 else:assert not downloads,manifest
assert all(m['mode'] in ('default','large') for m in p['monitors'])
print('PASS: production, inventory, all 6 upgrades, recipe unlock, turbo, pause, shop, automation, and update version checks (mock Fetch/Files).')
