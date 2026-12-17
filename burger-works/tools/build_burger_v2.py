# Build original Burger Works v2. Source artwork and Scratch graph helpers are from v1.1.
from pathlib import Path
src=Path('build_burger.py').read_text()
exec(src[:src.index('INIT=dict(')])
VERSION=2
BASE='https://raw.githubusercontent.com/chinoyuuki3-del/yuuki/main/burger-works/'
# Global game state; IDs remain unique throughout.
more=[
 ('stock','材料'),('capacity','倉庫容量'),('recipe','レシピ番号'),('recipeName','レシピ'),('use','必要材料'),('baseprice','基本単価'),('batchprice','出荷単価'),('batchrecipe','製造品'),('page','画面'),('running','運転'),('runName','運転状態'),('making','作業中'),('boost','ターボ残り'),('cooldown','再充電'),('boostFactor','ターボ倍率'),('warehouse','倉庫Lv'),('supplier','補充Lv'),('bonus','配送Lv'),('wcost','倉庫費用'),('ucost','補充費用'),('bcost','配送費用'),('orders','注文達成'),('amount','補充数'),('current','現在の版'),('latest','最新の版'),('busy','更新処理中')]
for k,n in more: V[k]=('v_'+str(len(V)),n)
INIT=dict(cash=150,sold=0,remain=10,queue=0,auto=0,speed=0,quality=0,acost=180,scost=120,qcost=250,goal=10,price=30,
 stock=30,capacity=60,recipe=1,recipeName='定番',use=1,baseprice=30,batchprice=30,batchrecipe=1,page=0,running=1,runName='稼働中',making=0,boost=0,cooldown=0,boostFactor=1,warehouse=0,supplier=0,bonus=0,wcost=300,ucost=400,bcost=280,orders=0,amount=0,current=VERSION,latest='',busy=0)
B={'start':'開始','page':'画面変更','recipe':'レシピ更新'}
def N(v):return num(v) if isinstance(v,(int,float)) else string(v)
def bc(g,k):return g.block('event_broadcast',{'BROADCAST_INPUT':[1,[11,B[k],k]]})
def on(g,k,ids,x=20,y=20):g.script('event_whenbroadcastreceived',ids,x,y,{'BROADCAST_OPTION':[B[k],k]})
def minus(g,a,b):return g.val('operator_subtract',a,b)
def rand(g,a,b):return [3,g.block('operator_random',{'FROM':a,'TO':b}),[4,'0']]
def both(g,a,b):return [2,g.block('operator_and',{'OPERAND1':a,'OPERAND2':b})]
def join(g,a,b):return [3,g.block('operator_join',{'STRING1':a,'STRING2':b}),[10,'']]
def round_(g,a):return [3,g.block('operator_round',{'NUM':a}),[4,'0']]
def showmon(g,k,show):return g.block('data_showvariable' if show else 'data_hidevariable',fields={'VARIABLE':field(k)})
def switchback(g,name):
  c=g.block('looks_backdrops',fields={'BACKDROP':[name,None]});g.b[c]['shadow']=True
  return g.block('looks_switchbackdropto',{'BACKDROP':[1,c]})
def visible(g,page):
  return g.branch(eq(g,var('page'),num(page)),[g.block('looks_show')],[g.block('looks_hide')])
def pagesprite(g,page):
  on(g,'start',[visible(g,page)],400,20)
  on(g,'page',[visible(g,page)],400,160)
def new_bg(shop=False):
 a=im(480,360,'#172433');d=drawer(a)
 box(d,(0,0,480,83),'#102035')
 txt(d,(11,12),'BURGER WORKS',15,'#ffca6d','lm')
 for x,w,label in [(10,111,'資金  ¥'),(126,110,'出荷数'),(241,110,'次の注文まで'),(356,114,'製造待ち')]:
  box(d,(x,30,x+w,78),'#213b4b',r=8);txt(d,(x+8,40),label,10,'#b8d1da','lm')
 if not shop:
  # Original three machines from v1.1, adjusted for the new controls.
  old=Image.open(io.BytesIO(assets[backdrop()['md5ext']]))
  a.alpha_composite(old.crop((0,86*S,480*S,234*S)),(0,0+86*S))
  txt(d,(12,240),'工場操作',9,'#d2e5f2','lm')
  for x,label in [(83,'クリックして製造'),(240,'まとめて10個予約')]:
   txt(d,(x,289),label,9,'#afc8d4')

 else:
  box(d,(10,89,470,124),'#213d4e',r=8)
  txt(d,(20,106),'設備ショップ',14,'#ffffff','lm')
  txt(d,(460,106),'購入後も製造は継続',10,'#9dcbd7','rm')
  for xx in [10,168,326]:
   for yy in [130,232]:box(d,(xx,yy,xx+144,yy+98),'#203444',r=9)
  txt(d,(11,345),'倉庫拡張で材料上限UP  /  自動補充は材料10以下で発動',9,'#a6c0cc','lm')
 return add(a,'設備' if shop else '工場')
def tile(label,sub,color,name,w=142,h=40):
 a=im(w,h);d=drawer(a);box(d,(0,4,w-1,h-1),'#0b1724',r=7);box(d,(0,0,w-1,h-5),color,r=7)
 txt(d,(w/2,11),label,14,'#102333');txt(d,(w/2,h-14),sub,9,'#173448')
 return add(a,name)
def small(label,w=66,active=False):
 a=im(w,23);d=drawer(a);box(d,(0,0,w-1,22),'#31536a' if not active else '#e2b56b',r=6);txt(d,(w/2,11),label,10,'#f2f8ff' if not active else '#132a3f')
 return add(a,label)
# Stage controller.
g=Graph()
g.script('event_whenflagclicked',[g.set(k,N(v)) for k,v in INIT.items()]+[switchback(g,'工場'),bc(g,'start'),bc(g,'page')],20,20)
factory_mons=['stock','recipeName','boost','runName']
shop_keys=['acost','scost','qcost','wcost','ucost','bcost','auto','speed','quality','warehouse','supplier','bonus']
on(g,'page',[g.branch(eq(g,var('page'),num(0)),[switchback(g,'工場')]+[showmon(g,k,True) for k in factory_mons]+[showmon(g,k,False) for k in shop_keys],[switchback(g,'設備')]+[showmon(g,k,False) for k in factory_mons]+[showmon(g,k,True) for k in shop_keys])],20,400)
# re-evaluate selected recipe
def apply_recipe(g):return [g.branch(eq(g,var('recipe'),num(1)),[g.set('recipeName',string('定番')),g.set('use',num(1)),g.set('baseprice',num(30))],[g.branch(eq(g,var('recipe'),num(2)),[g.set('recipeName',string('チーズ')),g.set('use',num(2)),g.set('baseprice',num(65))],[g.set('recipeName',string('特製')),g.set('use',num(3)),g.set('baseprice',num(110))])]),g.set('price',plus(g,var('baseprice'),mult(g,var('quality'),num(15))))]
# Independent ticking automation and cooling. Restock uses game cash only.
timer=[g.wait(num(1)),
 g.branch(both(g,gt(g,var('auto'),num(0)),eq(g,var('running'),num(1))),[g.branch(gt(g,plus(g,var('queue'),var('auto')),num(30)),[g.set('queue',num(30))],[g.change('queue',var('auto'))])]),
 g.branch(gt(g,var('boost'),num(0)),[g.change('boost',num(-1)),g.branch(eq(g,var('boost'),num(0)),[g.set('boostFactor',num(1))])]),
 g.branch(gt(g,var('cooldown'),num(0)),[g.change('cooldown',num(-1))]),
 g.branch(both(g,both(g,gt(g,var('supplier'),num(0)),lt(g,var('stock'),num(11))),not_(g,lt(g,var('cash'),num(100)))),[g.change('cash',num(-100)),g.change('stock',num(20))])]
on(g,'start',[g.forever(timer)],400,400)
targets=[make_target('ステージ',g,[new_bg(False),new_bg(True)],stage=True,layer=0)]
# Production line. Capture recipe/price before moving; one item finishes before pausing.
g=Graph()
def t():return divide(g,num(.70),mult(g,plus(g,num(1),mult(g,var('speed'),num(.4))),var('boostFactor')))
def choose_food(g):
 return g.branch(eq(g,var('batchrecipe'),num(1)),[g.costume('定番バーガー')],[g.branch(eq(g,var('batchrecipe'),num(2)),[g.costume('チーズバーガー')],[g.costume('特製バーガー')])])
loop=[g.set('making',num(1)),g.change('queue',num(-1)),g.change('stock',mult(g,var('use'),num(-1))),g.set('batchrecipe',var('recipe')),g.set('batchprice',var('price')),g.move(-177,13),g.costume('パン'),visible(g,0),g.glide(-162,13,t()),g.costume('パティ'),g.glide(0,13,t()),choose_food(g),g.glide(162,13,t()),g.costume('完成品'),g.glide(186,13,num(.18)),g.block('looks_hide'),g.set('making',num(0)),g.change('cash',var('batchprice')),g.change('sold',num(1)),g.change('remain',num(-1)),
 g.branch(lt(g,var('remain'),num(1)),[g.change('cash',mult(g,var('goal'),plus(g,num(15),mult(g,var('bonus'),num(5))))),g.change('orders',num(1)),g.change('goal',num(5)),g.set('remain',var('goal')),g.play('注文達成')],[g.play('出荷')])]
ready=both(g,both(g,gt(g,var('queue'),num(0)),eq(g,var('running'),num(1))),not_(g,lt(g,var('stock'),var('use'))))
on(g,'start',[g.block('looks_hide'),g.forever([g.branch(ready,loop,[g.wait(num(.05))])])])
on(g,'page',[g.branch(both(g,eq(g,var('page'),num(0)),eq(g,var('making'),num(1))),[g.block('looks_show')],[g.block('looks_hide')])],500,20)
def specialty(name,deluxe=False):
 a=im(68,58);d=drawer(a);oval(d,(7,48,61,55),'#0d1c2a66');burger(d,34,29,3)
 if deluxe:box(d,(11,35,57,41),'#985130',r=3);box(d,(10,32,58,35),'#69b448',r=2)
 else:poly(d,[(9,30),(59,30),(49,38),(39,32),(25,37),(19,31)],'#ffe65e')
 return add(a,name)
targets.append(make_target('流れるバーガー',g,[food_costume(1,'パン'),food_costume(2,'パティ'),food_costume(3,'定番バーガー'),specialty('チーズバーガー'),specialty('特製バーガー',True),food_costume(4,'完成品')],[sound('出荷',[(650,.075),(850,.08)]),sound('注文達成',[(523,.09),(659,.09),(784,.14)])],x=-177,y=13,visible=False,layer=1))
# Add six factory controls. Different pages have disjoint UI sprites.
def make_btn(name,sub,color,px,py,page,fn):
 g=Graph();g.script('event_whenthisspriteclicked',[g.branch(eq(g,var('page'),num(page)),fn(g))],20,20);pagesprite(g,page)
 targets.append(make_target(name,g,[tile(name,sub,color,name)],x=px-240,y=180-py,visible=page==0,layer=len(targets)))
def enqueue(g,n):return [g.branch(lt(g,var('queue'),num(30)),[g.branch(gt(g,plus(g,var('queue'),num(n)),num(30)),[g.set('queue',num(30))],[g.change('queue',num(n))])],[g.say('製造待ちがいっぱい！')])]
make_btn('製造 +1','1個の製造予約','#ffbf69',83,267,0,lambda g:enqueue(g,1))
make_btn('製造 +10','まとめて製造','#ffd68d',240,267,0,lambda g:enqueue(g,10))
def refill(g):
 return [g.set('amount',minus(g,var('capacity'),var('stock'))),g.branch(gt(g,var('amount'),num(20)),[g.set('amount',num(20))]),g.branch(gt(g,var('amount'),num(0)),[g.branch(not_(g,lt(g,var('cash'),mult(g,var('amount'),num(5)))),[g.change('cash',mult(g,var('amount'),num(-5))),g.change('stock',var('amount'))],[g.say('資金が足りない！')])],[g.say('倉庫は満杯！')])]
make_btn('材料補充','20個＝¥100','#89dcb8',397,267,0,refill)
def cycle(g):
 # 10 deliveries unlock cheese; 25 unlock special. Once unlocked, cycle without lockouts.
 return [g.branch(eq(g,var('recipe'),num(1)),[g.branch(gt(g,var('sold'),num(9)),[g.set('recipe',num(2))],[g.say('出荷10個でチーズ解放！')])],[g.branch(eq(g,var('recipe'),num(2)),[g.branch(gt(g,var('sold'),num(24)),[g.set('recipe',num(3))],[g.set('recipe',num(1))])],[g.set('recipe',num(1))])])]+apply_recipe(g)
make_btn('レシピ切替','出荷10 / 25で解禁','#f2b1dd',83,319,0,cycle)
make_btn('ターボ運転','10秒間の高速製造','#8fc9ff',240,319,0,lambda g:[g.branch(eq(g,var('cooldown'),num(0)),[g.set('boost',num(10)),g.set('cooldown',num(30)),g.set('boostFactor',num(2.5)),g.say('ターボON！')],[g.say('再充電中…')])])
make_btn('停止・再開','製造ラインを切替','#b5c7d6',397,319,0,lambda g:[g.branch(eq(g,var('running'),num(1)),[g.set('running',num(0)),g.set('runName',string('停止中'))],[g.set('running',num(1)),g.set('runName',string('稼働中'))])])
# Six equipment upgrades; every purchase is bounded by budget and max level.
upgrades=[('auto','acost','自動化','毎秒の予約数UP','#82d8b1',10,120),('speed','scost','高速化','製造時間を短縮','#8fc9ff',8,90),('quality','qcost','高級化','単価＋¥15','#e0aaff',10,180),('warehouse','wcost','倉庫拡張','容量＋40','#ffca79',5,250),('supplier','ucost','自動補充','材料10以下で補充','#a4dfcb',1,0),('bonus','bcost','配送強化','注文ボーナスUP','#f3a4a0',8,200)]
def upgrade(g,k,cost,maxlv,step):
 action=[g.change('cash',mult(g,var(cost),num(-1))),g.change(k,num(1))]
 if k=='quality':action.append(g.set('price',plus(g,var('baseprice'),mult(g,var('quality'),num(15)))))
 if k=='warehouse':action.append(g.change('capacity',num(40)))
 action += [g.change(cost,num(step)),g.branch(eq(g,var(k),num(maxlv)),[g.set(cost,string('MAX'))])]
 return [g.branch(lt(g,var(k),num(maxlv)),[g.branch(not_(g,lt(g,var('cash'),var(cost))),action,[g.say('資金が足りない！')])],[g.say('最高レベル！')])]
for i,(k,cost,name,sub,color,limit,step) in enumerate(upgrades):
 make_btn(name,sub,color,[82,240,398][i%3],[156,258][i//3],1,lambda g,k=k,cost=cost,limit=limit,step=step:upgrade(g,k,cost,limit,step))
# Two persistent navigation buttons.
for i,(label,page,px) in enumerate([('工場',0,259),('設備',1,326)]):
 g=Graph();g.script('event_whenthisspriteclicked',[g.set('page',num(page)),bc(g,'page')],20,20)
 targets.append(make_target(label+'タブ',g,[small(label,62)],x=px-240,y=167,layer=len(targets)))
# Official gallery Fetch and Files. Same protocol as Project56, but a separate endpoint.
g=Graph()
def update_check(g,download=False):
 fetch=[3,g.block('fetch_get',{'URL':string(BASE+'version.txt')}),[10,'']]
 if download:
  file=join(g,join(g,string('BURGER_WORKS_v'),var('latest')),string('.sb3'))
  url=join(g,string(BASE+'releases/'),join(g,join(g,string('BURGER_WORKS_v'),var('latest')),string('.sb3')))
  dl=g.block('files_downloadURL',{'url':url,'file':file})
 else: dl=None
 msg=g.block('looks_sayforsecs',{'MESSAGE':join(g,join(g,string('新版 v'),var('latest')),string(' が利用可能！')),'SECS':num(3)})
 newer=[msg,dl,g.say('新しいSB3を開いてね！')] if download else [msg]
 # Report-only at startup; pressing UPDATE explicitly permits a single download.
 valid=both(g,both(g,gt(g,var('latest'),num(0)),lt(g,var('latest'),num(1000000))),eq(g,var('latest'),round_(g,var('latest'))))
 # If download is False, avoid constructing the file and URL reporters above to prevent orphans.
 return [g.branch(eq(g,var('busy'),num(0)),[g.set('busy',num(1)),g.set('latest',fetch),g.branch(valid,[g.set('latest',round_(g,var('latest'))),g.branch(gt(g,var('latest'),var('current')),newer,[g.say('最新版です！')] if download else None)],[g.say('更新情報の取得に失敗')]),g.set('busy',num(0))])]
# Remove orphan blocks from reporter construction on the non-download path.
on(g,'start',update_check(g,False),20,20)
g.script('event_whenthisspriteclicked',update_check(g,True),400,20)
# Explicit U key also triggers download, matching previous Project56.
g.script('event_whenkeypressed',update_check(g,True),820,20,{'KEY_OPTION':['u',None]})
g.b={k:v for k,v in g.b.items() if v['topLevel'] or v['parent'] is not None}
# Clear any descendants of the unused report-only URL and filename.
while True:
 orphan=[k for k,v in g.b.items() if not v['topLevel'] and v['parent'] not in g.b]
 if not orphan:break
 for k in orphan:del g.b[k]
targets.append(make_target('アップデート',g,[small('UPDATE v2',92,True)],x=417-240,y=167,layer=len(targets)))
# Monitor definitions use valid string modes, matching Scratch and TurboWarp v1.1 fix.
monitors=[]
def mon(k,x,y,mode='default',visible=True):
 monitors.append(dict(id=V[k][0],mode=mode,opcode='data_variable',params={'VARIABLE':V[k][1]},spriteName=None,value=INIT[k],width=0,height=0,x=x,y=y,visible=visible,sliderMin=0,sliderMax=100,isDiscrete=True))
for k,x in [('cash',20),('sold',136),('remain',251),('queue',366)]:mon(k,x,49,'large')
mon('stock',333,288)
for k,x in [('recipeName',19),('boost',177),('runName',335)]:mon(k,x,340)
for i,(k,cost,*_) in enumerate(upgrades):
 x=[20,178,336][i%3];y=[180,282][i//3]
 mon(cost,x,y,visible=False);mon(k,x,y+23,visible=False)
project=dict(targets=targets,monitors=monitors,extensions=['fetch','files'],extensionURLs={e:f'https://extensions.turbowarp.org/{e}.js' for e in ['fetch','files']},meta={'semver':'3.0.0','vm':'0.2.0','agent':'Burger Works v2'})
# All edges and fields checked.
allids=set()
for target in targets:
 blocks=target['blocks']
 for k,b in blocks.items():
  assert k not in allids;allids.add(k)
  if b['topLevel']:assert b['parent'] is None
  else:assert b['parent'] in blocks,(target['name'],k,b)
  if b['next']:assert blocks[b['next']]['parent']==k
  for inp in b['inputs'].values():
   if isinstance(inp[1],str):assert blocks[inp[1]]['parent']==k
   elif isinstance(inp[1],list) and inp[1][0]==12:assert inp[1][2] in targets[0]['variables']
 for a in target['costumes']+target['sounds']:assert a['md5ext'] in assets
# Include referenced assets only.
used={a['md5ext'] for t in targets for a in t['costumes']+t['sounds']}
p=ROOT/'BURGER_WORKS_v2.sb3'
with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
 z.writestr('project.json',json.dumps(project,ensure_ascii=False,separators=(',',':')))
 for name in sorted(used):z.writestr(name,assets[name])
with zipfile.ZipFile(p) as z:
 assert z.testzip() is None
 print('Built',p,p.stat().st_size,'bytes;',len(targets),'targets,',len(allids),'blocks,',len(monitors),'monitors.')
 for shop in [False,True]:
  preview=Image.open(io.BytesIO(assets[targets[0]['costumes'][int(shop)]['md5ext']])).convert('RGBA')
  for t in targets[2:]:
   if shop and t in targets[2:8]:continue
   if not shop and t in targets[8:14]:continue
   a=Image.open(io.BytesIO(assets[t['costumes'][0]['md5ext']])).convert('RGBA')
   preview.alpha_composite(a,(int((240+t['x'])*2-a.width/2),int((180-t['y'])*2-a.height/2)))
  preview.save(ROOT/('shop-preview.png' if shop else 'factory-preview.png'))
