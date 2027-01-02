import json
def line(f,z,ws,t0,each=.17,**k):
    w=ws.split(' '); return dict(f=f,z=z,w=[[x,round(t0+i*each,2)] for i,x in enumerate(w)],**k)
can='p/can.png'; HW=0.416       # width / height of the can picture
def prod(cx,top,h): return dict(src=can,x=round(cx-h*HW/2),y=top,w=round(h*HW),foot=top+h)
S=[
dict(type='hook',t=0,**{'in':[0,190,1.16],'out':[-130,-40,1.12],'drift':[0,-26,.03]},circle=[665,450,205],box=[232,186,616,820],product=prod(540,196,790),rule=1398,rule_at=1.15,
 text=dict(x=120,y=1072,lines=[line('i',56,'Pourquoi certaines',.12),line('b',108,'MARQUES FONT',.62,.24,gap=4,lh=.98),line('b',108,'PLUS PREMIUM ?',1.12,.24,lh=.98)]),
 note=dict(x=124,y=1424,lines=[]),prop=dict(src='p/prop.png',x=-150,y=1560,w=520)),
dict(type='close',t=3.125,**{'in':[330,30,.94],'out':[0,210,.95],'drift':[-34,0,.035]},product=prod(178,190,1330),
 text=dict(x=478,y=360,lines=[line('i',66,'ce n’est pas le',.1,.14,dx=40),line('b',236,'Logo',.55,gap=-34)]),
 note=dict(x=1000,y=1560,al='r',lines=[line('n',44,'Tout le monde a un logo.',.7,.05,c='#5d5c57'),line('n',50,'La valeur se ressent.',1.0,.08,st='font-weight:650')])),
dict(type='colors',t=5.0,**{'in':[0,-240,1.04],'out':[150,0,1.35],'drift':[0,20,.02]},swatches=['#0b3d27','#17a366','#c8d84a'],sw_y=560,product=prod(540,790,690),
 text=dict(x=540,y=300,al='c',lines=[line('i',64,'ni même les',.1,.14),line('b',150,'COULEURS',.6,gap=-8)]),
 note=dict(x=540,y=1580,al='c',lines=[line('n',44,'La couleur attire le regard.',.85,.05,c='#5d5c57'),line('n',50,'L’harmonie le retient.',1.2,.08,st='font-weight:650')]),prop=dict(src='p/prop.png',x=690,y=1010,w=760)),
dict(type='detail',t=7.5,**{'in':[-60,60,1.35],'out':[-150,200,1.02],'drift':[14,16,.05]},picture=dict(src='p/macro.png',x=330,y=470,w=920),
 text=dict(x=92,y=300,lines=[line('i',60,'ce sont les',.12,.16),line('b',118,'DÉTAILS.',.55,gap=14)]),note=dict(x=96,y=512,lines=[line('n',44,'Une goutte, un reflet,',.85,.08),line('n',44,'du métal.',1.1)]),line='M392 566H610L800 800',mark=''),
dict(type='path',t=10.0,**{'in':[-260,330,1.12],'out':[260,0,1.06],'drift':[0,-30,.05]},words=['Espace','Mouvement','Expérience'],at=[.55,1.3,2.05]),
dict(type='float',t=13.75,**{'in':[-60,120,.86],'out':[-240,-10,.97],'drift':[-10,-24,.03]},product=dict(src=can,x=395,y=600,w=400,rot=24),front=dict(src='p/ribbon.png',x=170,y=-90,w=1050),
 text=dict(x=112,y=300,lines=[line('i',64,'Chaque élément',.12,.2),line('m',128,'raconte',.55,gap=4),line('m',128,'une histoire.',.85,lh=.96)])),
dict(type='final',t=16.25,**{'in':[260,0,1.05],'drift':[-6,0,.02]},big='SNAKER',big_size=520,figure=dict(src='p/figure.png',x=640,y=210,w=560),
 text=dict(x=48,y=592,lines=[line('s',94,'Une grande marque',.15,.2),line('i',50,'se regarde.',.95,.16,gap=4,c='#4a4946')]),strike=[44,728,246,1.75],
 bar=dict(y=776,w=735,h=104,at=2.0,text=dict(x=50,y=787,lines=[line('c',91,'ELLE SE RESSENT.',2.12,.22,c='#fff',lh=.95)])),tag_at=1.7,handle='@snaker010')]
S[0]['note']['lines']=[line('n',40,'Rarement une grande idée.',1.4,.05),line('n',40,'Souvent des détails bien faits.',1.75,.05,c='#5d5c57',gap=6)]
json.dump(dict(colors=dict(paper='#FBFAF6',ink='#0d0d0c',soft='#dff3e6',accent='#0c9a5b',accent2='#0b8f53'),brand='Snaker Studio',dur=21.25,beat=.625,scenes=S),open('film.json','w'),ensure_ascii=False,indent=1)
