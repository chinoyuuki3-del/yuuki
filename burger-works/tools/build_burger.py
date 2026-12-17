import io, json, hashlib, zipfile, math, wave, struct
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
ROOT=Path.cwd()
S=2
assets={}
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
REG='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def im(w,h,bg=None): return Image.new('RGBA',(w*S,h*S),bg or (0,0,0,0))
def drawer(img): return ImageDraw.Draw(img)
def box(d,b,fill,outline=None,width=1,r=0):
    p=tuple(round(t*S) for t in b)
    if r: d.rounded_rectangle(p,radius=r*S,fill=fill,outline=outline,width=width*S)
    else: d.rectangle(p,fill=fill,outline=outline,width=width*S)
def oval(d,b,fill,outline=None,width=1): d.ellipse(tuple(round(t*S) for t in b),fill=fill,outline=outline,width=width*S)
def line(d,pts,fill,width=1): d.line([(round(x*S),round(y*S)) for x,y in pts],fill=fill,width=width*S,joint='curve')
def poly(d,pts,fill): d.polygon([(round(x*S),round(y*S)) for x,y in pts],fill=fill)
def txt(d,pos,s,size,fill='#ffffff',anchor='mm',bold=True):
    d.text(tuple(round(t*S) for t in pos),s,font=ImageFont.truetype(FONT if bold else REG,size*S,index=0),fill=fill,anchor=anchor)
def add(img,name):
    f=io.BytesIO();img.save(f,format='PNG'); b=f.getvalue(); md=hashlib.md5(b).hexdigest()
    assets[md+'.png']=b
    return dict(name=name,bitmapResolution=2,dataFormat='png',assetId=md,md5ext=md+'.png',rotationCenterX=img.width/2,rotationCenterY=img.height/2)
# Sprite art
def burger(d,x,y,step=3, scale=1):
    def b(a): return tuple((v*scale+(x if i%2==0 else y)) for i,v in enumerate(a))
    def r(a,c,rad=3): box(d,b(a),c,r=max(1,round(rad*scale)))
    def e(a,c): oval(d,b(a),c)
    r((-23,11,23,19),'#d88938',6);r((-21,12,21,16),'#ffc66c',4)
    if step>=2:
        r((-24,1,24,12),'#733b26',5);r((-23,2,23,5),'#965434',3)
        poly(d,[(x+a*scale,y+c*scale) for a,c in [(-23,1),(23,1),(16,8),(10,4),(-9,7),(-15,3)]],'#ffd64b')
    if step>=3:
        r((-24,-4,24,1),'#6bb549',3)
        r((-21,-8,21,-3),'#d95841',3)
        e((-24,-25,24,0),'#d88938');r((-24,-12,24,-2),'#eaa54b',5)
        e((-21,-25,21,-7),'#ffbe64')
        for a,c in [(-12,-17),(3,-20),(12,-13),(-1,-11),(-16,-10)]:
            line(d,[(x+a*scale,y+c*scale),(x+(a+3)*scale,y+(c+1)*scale)],'#fff0b7',1)
def backdrop():
    a=im(480,360,'#172433');d=drawer(a)
    box(d,(0,0,480,83),'#102035')
    txt(d,(13,12),'BURGER WORKS',17,'#ffca6d','lm')
    txt(d,(466,13),'ハンバーガー工場',12,'#c9deeb','rm')
    for x,w,label in [(10,111,'資金  ¥'),(126,110,'出荷数'),(241,110,'次の注文まで'),(356,114,'製造待ち')]:
        box(d,(x,30,x+w,78),'#213b4b',r=8)
        txt(d,(x+8,40),label,10,'#b8d1da','lm')
    box(d,(10,90,470,233),'#25394a',r=10)
    # factory tiled wall
    for x in range(20,466,22): line(d,[(x,98),(x,164)],'#2b4152')
    for y in range(99,169,18): line(d,[(17,y),(463,y)],'#2b4152')
    for x,l,col in [(78,'01  焼く','#ff9e62'),(240,'02  組み立て','#7fd5a4'),(402,'03  包装','#83c7ff')]:
        box(d,(x-55,98,x+55,114),'#172a3a',r=5)
        txt(d,(x,106),l,10,col)
        box(d,(x-47,119,x+47,170),'#526a7b',r=6)
        box(d,(x-43,123,x+43,166),'#364c5b',r=4)
        box(d,(x-36,127,x+36,162),'#102433',r=4)
        oval(d,(x+35,120,x+41,126),col)
        # motifs for each station
        if x==78:
            box(d,(x-30,147,x+30,158),'#6f4533',r=4)
            for k in range(-23,30,10): line(d,[(x+k,151),(x+k,155)],'#f7b975')
            for k in [-14,0,14]: line(d,[(x+k,143),(x+k-3,138),(x+k,133)],'#ffb06e',2)
        elif x==240:
            burger(d,x,146,3,0.65)
        else:
            box(d,(x-24,133,x+24,158),'#f6d598',r=3)
            poly(d,[(x-24,133),(x,144),(x+24,133)],'#fff1c5')
            box(d,(x-10,143,x+10,149),'#d48747',r=2)
    # belt
    box(d,(18,174,462,210),'#102532',r=10)
    box(d,(21,177,459,199),'#657e8a',r=8)
    for x in range(31,458,19):
        line(d,[(x,178),(x-7,198)],'#304c59',2)
    box(d,(22,199,458,207),'#354e5b',r=4)
    for x in [36,126,216,306,396,444]: oval(d,(x-4,200,x+4,207),'#a2b6bf')
    txt(d,(19,221),'注文達成でボーナス！',10,'#b6cbd6','lm')
    txt(d,(461,221),'ベルトコンベア',10,'#7c9caf','rm')
    txt(d,(12,245),'操作・設備強化',12,'#c9deeb','lm')
    for x,l in [(69,'クリックで追加'),(183,'毎秒の製造数UP'),(297,'製造時間を短縮'),(411,'商品単価をUP')]:
        txt(d,(x,309),l,9,'#aec5d2')
    txt(d,(69,330),'最大30個まで',9,'#91a6b5');txt(d,(69,344),'製造予約が可能',9,'#91a6b5')
    return add(a,'工場')
def button(label,sub,color,key):
    a=im(108,46);d=drawer(a)
    box(d,(0,4,107,45),'#0b1724',r=9)
    box(d,(0,0,107,40),color,r=9)
    box(d,(4,3,103,7),'#ffffff20',r=3)
    txt(d,(54,13),label,15,'#102333')
    txt(d,(54,29),sub,10,'#173448')
    return add(a,key)
def food_costume(step,name):
    a=im(68,58);d=drawer(a);oval(d,(7,48,61,55),'#0d1c2a66')
    if step<4: burger(d,34,29,step)
    else:
        box(d,(7,17,61,48),'#cf9e60',r=5)
        box(d,(6,13,62,30),'#f8d799',r=5)
        poly(d,[(7,25),(34,36),(61,25),(61,46),(34,53),(7,46)],'#e8b979')
        line(d,[(34,36),(34,52)],'#b78348',2)
        oval(d,(26,31,42,42),'#ffb957');txt(d,(34,36),'B',9,'#724626')
    return add(a,name)
def sound(name,notes):
    b=io.BytesIO(); rate=22050
    with wave.open(b,'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate)
        frames=[]
        for fq,dur in notes:
            for i in range(int(rate*dur)):
                t=i/rate; env=min(1,t/0.012)*max(0,1-t/dur)**1.6
                frames.append(struct.pack('<h',int(3300*env*(math.sin(2*math.pi*fq*t)+0.3*math.sin(4*math.pi*fq*t)))))
        w.writeframes(b''.join(frames))
    data=b.getvalue();md=hashlib.md5(data).hexdigest();assets[md+'.wav']=data
    return dict(name=name,assetId=md,dataFormat='wav',format='',rate=rate,sampleCount=len(frames),md5ext=md+'.wav')
# Scratch graph builder
V={k:('v_'+str(i),n) for i,(k,n) in enumerate([
 ('cash','資金'),('sold','出荷数'),('remain','注文残り'),('queue','製造待ち'),('auto','自動化Lv'),('speed','高速化Lv'),('quality','高級化Lv'),('acost','自動化費用'),('scost','高速化費用'),('qcost','高級化費用'),('goal','注文数'),('price','販売価格')])}
B={'start':'開始'}
def lit(v,kind=4): return [1,[kind,str(v)]]
def var(k): return [3,[12,V[k][1],V[k][0]],[4,'0']]
def field(k): return [V[k][1],V[k][0]]
def num(v): return lit(v)
def string(v): return lit(v,10)
def msg(): return [1,[11,'開始','start']]
class Graph:
    serial=0
    def __init__(self):
        Graph.serial+=1; self.prefix="t"+str(Graph.serial)+"_"; self.b={}; self.n=0
    def block(self,op,inputs=None,fields=None):
        self.n+=1;k=self.prefix+'b'+str(self.n)
        self.b[k]=dict(opcode=op,next=None,parent=None,inputs=inputs or {},fields=fields or {},shadow=False,topLevel=False)
        for v in (inputs or {}).values():
            if len(v)>1 and isinstance(v[1],str):
                self.b[v[1]]['parent']=k
        return k
    def val(self,op,a,b): return [3,self.block(op,{'NUM1':a,'NUM2':b}),[4,'0']]
    def cond(self,op,a,b): return [2,self.block(op,{'OPERAND1':a,'OPERAND2':b})]
    def set(self,k,v): return self.block('data_setvariableto',{'VALUE':v},{'VARIABLE':field(k)})
    def change(self,k,v): return self.block('data_changevariableby',{'VALUE':v},{'VARIABLE':field(k)})
    def wait(self,v):return self.block('control_wait',{'DURATION':v})
    def sub(self,ids):
        self.chain(ids)
        return [2,ids[0]]
    def branch(self,cond,yes,no=None):
        inp={'CONDITION':cond,'SUBSTACK':self.sub(yes)}
        if no: inp['SUBSTACK2']=self.sub(no)
        return self.block('control_if_else' if no else 'control_if',inp)
    def forever(self,ids): return self.block('control_forever',{'SUBSTACK':self.sub(ids)})
    def chain(self,ids):
        for a,b in zip(ids,ids[1:]):
            self.b[a]['next']=b;self.b[b]['parent']=a
    def script(self,hat,ids,x,y,fields=None):
        h=self.block(hat,fields=fields);self.b[h].update(topLevel=True,x=x,y=y)
        self.chain([h]+ids)
    def start(self,ids,x=20,y=20):self.script('event_whenbroadcastreceived',ids,x,y,{'BROADCAST_OPTION':['開始','start']})
    def say(self,s):return self.block('looks_sayforsecs',{'MESSAGE':string(s),'SECS':num(1)})
    def costume(self,name):
        c=self.block('looks_costume',fields={'COSTUME':[name,None]});self.b[c]['shadow']=True
        return self.block('looks_switchcostumeto',{'COSTUME':[1,c]})
    def move(self,x,y):return self.block('motion_gotoxy',{'X':num(x),'Y':num(y)})
    def glide(self,x,y,t):return self.block('motion_glidesecstoxy',{'SECS':t,'X':num(x),'Y':num(y)})
    def play(self,name):
        k=self.block('sound_sounds_menu',fields={'SOUND_MENU':[name,None]});self.b[k]['shadow']=True
        return self.block('sound_play',{'SOUND_MENU':[1,k]})
def plus(g,a,b):return g.val('operator_add',a,b)
def mult(g,a,b):return g.val('operator_multiply',a,b)
def divide(g,a,b):return g.val('operator_divide',a,b)
def lt(g,a,b):return g.cond('operator_lt',a,b)
def gt(g,a,b):return g.cond('operator_gt',a,b)
def eq(g,a,b):return g.cond('operator_equals',a,b)
def not_(g,a):return [2,g.block('operator_not',{'OPERAND':a})]
def make_target(name,graph,costumes,sounds=[],x=0,y=0,size=100,visible=True,layer=1,stage=False):
    d=dict(isStage=stage,name=name,variables={},lists={},broadcasts={},blocks=graph.b,comments={},currentCostume=0,costumes=costumes,sounds=sounds,volume=55,layerOrder=layer)
    if stage:d.update(variables={V[k][0]:[V[k][1],v] for k,v in INIT.items()},broadcasts=B,tempo=60,videoTransparency=50,videoState='off',textToSpeechLanguage=None)
    else:d.update(visible=visible,x=x,y=y,size=size,direction=90,draggable=False,rotationStyle="don't rotate")
    return d
INIT=dict(cash=100,sold=0,remain=10,queue=0,auto=0,speed=0,quality=0,acost=180,scost=120,qcost=250,goal=10,price=30)
g=Graph()
g.script('event_whenflagclicked',[g.set(k,num(v)) for k,v in INIT.items()]+[g.block('event_broadcast',{'BROADCAST_INPUT':msg()})],20,20)
g.start([g.forever([g.wait(num(1)),g.branch(gt(g,var('auto'),num(0)),[g.branch(gt(g,plus(g,var('queue'),var('auto')),num(30)),[g.set('queue',num(30))],[g.change('queue',var('auto'))])])])],400,20)
targets=[make_target('ステージ',g,[backdrop()],stage=True,layer=0)]
g=Graph()
# manufacturing time per station decreases with speed upgrades
def t():return divide(g,num(0.70),plus(g,num(1),mult(g,var('speed'),num(0.40))))
loop=[g.change('queue',num(-1)),g.move(-177,13),g.costume('パン'),g.block('looks_show'),
      g.glide(-162,13,t()),g.costume('パティ'),g.glide(0,13,t()),g.costume('バーガー'),g.glide(162,13,t()),g.costume('完成品'),g.glide(186,13,num(.22)),g.block('looks_hide'),g.change('cash',var('price')),g.change('sold',num(1)),g.change('remain',num(-1)),
      g.branch(lt(g,var('remain'),num(1)),[g.change('cash',mult(g,var('goal'),num(15))),g.change('goal',num(5)),g.set('remain',var('goal')),g.play('注文達成')],[g.play('出荷')])]
g.start([g.block('looks_hide'),g.forever([g.branch(gt(g,var('queue'),num(0)),loop,[g.wait(num(.05))])])])
targets.append(make_target('流れるバーガー',g,[food_costume(i,n) for i,n in enumerate(['パン','パティ','バーガー','完成品'],1)],[sound('出荷',[(650,.075),(850,.08)]),sound('注文達成',[(523,.09),(659,.09),(784,.14)])],x=-177,y=13,visible=False,layer=1))
g=Graph()
g.script('event_whenthisspriteclicked',[g.branch(lt(g,var('queue'),num(30)),[g.change('queue',num(1))],[g.say('製造待ちがいっぱい！')])],20,20)
targets.append(make_target('製造ボタン',g,[button('製造 +1','バーガーを作る','#ffbf69','製造')],x=-171,y=-98,layer=2))
for i,(k,cost,name,sub,color,maxlv) in enumerate([
    ('auto','acost','自動化','設備購入','#82d8b1',10),
    ('speed','scost','高速化','設備購入','#8fc9ff',8),
    ('quality','qcost','高級化','レシピ研究','#e0aaff',10)]):
    g=Graph()
    # max level and money check; prices increase after each purchase
    action=[g.change('cash',mult(g,var(cost),num(-1))),g.change(k,num(1))]
    if k=='quality':action.append(g.change('price',num(15)))
    action.append(g.set(cost,plus(g,var(cost),num({'auto':120,'speed':90,'quality':180}[k]))))
    action.append(g.branch(eq(g,var(k),num(maxlv)),[g.set(cost,string('MAX'))]))
    g.script('event_whenthisspriteclicked',[g.branch(lt(g,var(k),num(maxlv)),[g.branch(not_(g,lt(g,var('cash'),var(cost))),action,[g.say('資金が足りない！')])],[g.say('最高レベル！')])],20,20)
    targets.append(make_target(name+'ボタン',g,[button(name,sub,color,name)],x=-57+i*114,y=-98,layer=3+i))
# Native monitors (large mode for metrics, compact for prices)
monitors=[]
def mon(k,x,y,mode=2):
    monitors.append(dict(id=V[k][0],mode='large' if mode==2 else 'default',opcode='data_variable',params={'VARIABLE':V[k][1]},spriteName=None,value=INIT[k],width=0,height=0,x=x,y=y,visible=True,sliderMin=0,sliderMax=100,isDiscrete=True))
for k,x in [('cash',20),('sold',136),('remain',251),('queue',366)]:mon(k,x,49)
for k,x in [('acost',130),('scost',244),('qcost',358)]:mon(k,x,315,1)
for k,x in [('auto',130),('speed',244),('quality',358)]:mon(k,x,337,1)
project=dict(targets=targets,monitors=monitors,extensions=[],meta={'semver':'3.0.0','vm':'0.2.0','agent':'Burger Works'})
# Validate graph edges, variables, costumes, archive
for t in targets:
    blocks=t['blocks']
    for k,b in blocks.items():
        if b['topLevel']: assert b['parent'] is None
        else: assert b['parent'] in blocks,(t['name'],k,b)
        if b['next']: assert blocks[b['next']]['parent']==k
        for inp in b['inputs'].values():
            if isinstance(inp[1],str):assert blocks[inp[1]]['parent']==k
            elif isinstance(inp[1],list) and inp[1][0]==12:assert inp[1][2] in targets[0]['variables']
    for a in t['costumes']+t['sounds']:assert a['md5ext'] in assets
p=ROOT/'BURGER_WORKS_v1.1.sb3'
with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('project.json',json.dumps(project,ensure_ascii=False,separators=(',',':')))
    for name,b in assets.items():z.writestr(name,b)
with zipfile.ZipFile(p) as z:
    assert z.testzip() is None
    p2=json.loads(z.read('project.json'))
    assert len(p2['targets'])==6 and len(p2['monitors'])==10
    assert all(m['mode'] in ('default','large','slider','list') for m in p2['monitors'])
    ids=[k for t in p2['targets'] for k in t['blocks']]
    assert len(ids)==len(set(ids))
    for t in p2['targets']:
        for c in t['costumes']:
            img=Image.open(io.BytesIO(z.read(c['md5ext'])))
            assert (c['rotationCenterX'],c['rotationCenterY'])==(img.width/2,img.height/2)
# Composite static preview for internal inspection
preview=Image.open(io.BytesIO(assets[targets[0]['costumes'][0]['md5ext']])).convert('RGBA')
for t in targets[2:]:
    a=Image.open(io.BytesIO(assets[t['costumes'][0]['md5ext']])).convert('RGBA')
    preview.alpha_composite(a,(int((240+t['x'])*2-a.width/2),int((180-t['y'])*2-a.height/2)))
preview.save(ROOT/'preview.png')
print('Project',p,'bytes',p.stat().st_size,'sprites',len(targets),'blocks',sum(len(t['blocks']) for t in targets),'assets',len(assets))
