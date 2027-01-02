# Dad's second memory: Bellevue Spur, 12 October 1917. The soldiers, weapons and words of Le Quesnoy (build_lq.py) on ground made by bel.js.
D='/home/claude/gdc/';T=open(D+'build_lq.py').read()
def t(a,b,n=1):
    global T
    assert T.count(a)==n,(T.count(a),a[:110]);T=T.replace(a,b)
def tc(a,b,new):
    global T
    i=T.index(a);j=T.index(b,i+len(a));T=T[:i]+new+T[j:]
tc('cut("/* ---------- Carentan: the junction"','cut("/* shallow ditches on both sides"','cut("/* ---------- Carentan: the junction","/* shallow ditches on both sides",open(D+"bel.js").read())\n')
tc('# ---------- houses','cut("const HMG=house("','hs=[]\nDR=open(D+"dress18.js").read();a_=DR.index("/* --- the ground in front of the first wall --- */");b_=DR.index("{const o=add(merge(M)");DR=DR[:a_]+open(D+"bel_dress.js").read()+DR[b_:]\n')
tc('wallLine([[30,-52],[36,-34]]','"""+open(D+\'dress18.js\').read()','const DECK=[],LAD=[];\n')
t("\"\"\"+open(D+'dress18.js').read()+open(D+'civ18.js').read()+\"\"\"","\"\"\"+DR+open(D+'civ18.js').read()+\"\"\"")
tc('LAD.push({b:[-128.75','\n""")','')
t('"[[20.5,-58],[29.6,-24],[41,10],[65,4.2],[98,-17]]"','"[]"')
t('"wire(-137,20,-134,34);wire(-134,46,-128,58);wire(-133,36,-133,45);wire(-32,30,-30,44);wire(-30,48,-32,64);"','""')
t('const HL=[[[-170,58],[-160,66],[-150,78],[-140,94]],[[-170,14],[-156,4],[-148,-12],[-150,-40]],[[-172,-30],[-150,-55]]];','const HL=[];')
t('"[[-117,41],[-101,12],[-7,40],[-6.6,60],[11,-11],[14.6,6],[32.4,-23],[55.6,8]]"','"[]"')
t("pr('trunk',-140,44,.5,1.3,{b:[1.6,.17,.2]});pr('trunk',-24,40,2.1,1.2);","")
t("if(H(x,z)<-1.6&&!deck(x,z)","if(H(x,z)<-3.55&&!deck(x,z)");t("P[k*3+1]<-1.4","P[k*3+1]<-3.7")
tc('cut("const PH=[\\n"','r("if(n==3){G.bz=','''cut("const PH=[\\n","/* nearest open ground to a point */",open(D+"bel_play.js").read()+r"""const PH=[
 {t:'The boards',d:'You did not step off the boards.',m:BV.end.map(v=>+v.toFixed(1)),hr:BV.hr,cp:BV.duck[1].map(v=>+v.toFixed(1)),e:[]},
 {t:'What had been a farm',d:'The others had gone in first.',m:BV.farm.map(v=>+v.toFixed(1)),hr:BV.hr+.45,cp:BV.end.map(v=>+v.toFixed(1)),e:[...[0,1,2,3].map(i=>[BV.farm[0]+BV.q(2,12),BV.farm[1]+BV.q(-16,16),'kar'])]},
 {t:'The wire',d:'Nobody had cut the wire.',m:[+(BV.wx-3).toFixed(1),+BV.z2.toFixed(1)],hr:BV.hr+1.1,cp:BV.farm.map(v=>+v.toFixed(1)),e:[0,1,2,3,4].map(i=>[BV.wx+BV.q(12,20),BV.q(-30,70),'kar'])},
 {t:'The day after',d:'What we could carry.',m:[+((BV.farm[0]+BV.wx)/2).toFixed(1),+BV.farm[1].toFixed(1)],hr:BV.hr+3,cp:BV.farm.map(v=>+v.toFixed(1)),e:[]}];
""")
''')
t('''regions();G.stk=0;G.surr=0;G.cfT=0;lowerFlags();civOff();")''','''regions();G.stk=0;G.surr=0;G.cfT=0;lowerFlags();civOff();belStart(n);")''')
tc('s=s.replace("if(G.ph<2&&G.n0&&"','r("function next(){"','s=s.replace("if(G.ph<2&&G.n0&&","if(0&&G.n0&&",1);r("if(G.ph<2){if(!en.length)return next();","if(bel(dt,en))return;mk=G.belMk||mk;if(0){")\n')
t('"[[88,4.5,-14,1.1],[-150,.3,-20,.5]]"','"[[400,5,400,.1]]"');t('[[88,12,-14,1.1],','[[399,6,400,1],')
t("P={p:V(-157,4,38)","P={p:V(BV.duck[1][0],4,BV.duck[1][1])");t("return[-140,40,12];","return[BV.duck[3][0],BV.duck[3][1],12];")
t('"[[-141,36],[-139,43],[-145,30],[-147,46]]"','"[2,3,4,5].map(i=>snap(BV.duck[i][0]+2,BV.duck[i][1]+.2))"')
tc('s[:i]+"const SHOT=[','+s[j:]','s[:i]+"const SHOT=[3,7].map(i=>{const p=BV.duck[i],q=BV.duck[i+2];return{l:22,a:[p[0],H(...p)+1.9,p[1]+1.5],b:[p[0]+5,H(...p)+2.1,p[1]+1.2],c:[q[0]+10,H(...q)+1.5,q[1]],d:[q[0]+14,H(...q)+1.7,q[1]-2],f:[46,43]}})"');t('f:[46,43]}})"+s[j:]','f:[46,43]}})"+s[j+1:]')
t('"308+(h-12)/24"','"285+(h-12)/24"');t("'Building Le Quesnoy'","'Finding the place again'")
t("try{const r=await load_('a/vis18.bin');if(!r.ok)throw 0;\")","try{throw 0;const r=0;\")")
i=T.rindex('s+="""\n/* ---------- as his father told it');j=T.index("open(D+'quesnoy.mjs'");T=T[:i]+'''
r("if(!h.waves)spawn(away(extra(2,h.m)))","if(n>0&&n<3&&!h.waves)spawn(away(extra(2,h.m)))");r("if(n==0)later(7,()=>{if(G.calm>0)note('They have not seen you yet. Look around, give your orders, then move up')});","")
r("$('use').hidden=true;document.body.classList.add('blk');setPhase(G.ph+1);later(.15,regroup);later(1.1,()=>document.body.classList.remove('blk'))}","$('use').hidden=true;setPhase(G.ph+1)}")
r("function yieldUp(s){if(","function yieldUp(s){if(G.ph<3||")
r("for(const s of soldiers)if(s.f=='us'&&s.rd&&!s.dead)treat(s);","for(const s of soldiers)if(s.f=='us'&&s.rd&&!s.dead&&!s.bel)treat(s);")
r("for(let i=0;i<500&&T_.apple.length<30;i++)","for(let i=0;i<0;i++)");r("for(let i=0;i<230;i++){const a=R()*7,q=RR(112,360)","for(let i=0;i<0;i++){const a=R()*7,q=RR(112,360)")
i=s.index(" for(const[x,z]of[[-100,38],[-92,20]");j=s.index("\\n",i);s=s[:i]+s[j:]
r("l.length<(touch?7000:46000)","l.length<700")
r("const sp=(run?5.8:","const sp=mudAt(P.p.x,P.p.z)*(run?5.8:")
r("function moveTo(s,x,z,sp,dt){if(s.vt?.lad","function moveTo(s,x,z,sp,dt){sp*=.25+.75*mudAt(s.x,s.z);if(s.vt?.lad")
r("for(const[q,a]of[[[[50,-42]","for(const[q,a]of[].concat([])||[[[[50,-42]")
s+="""
/* the air that morning */G.nt=[BV.mist,1,.54,.21,0,1];G.BV=BV;G.GN={road:[BV.duck],hedge:BV.belt.map(b=>[[b[0],b[1]],[b[2],b[3]]]),H:[{x:BV.farm[0],z:BV.farm[1],w:8,d:7,a:.3,barn:1},...BV.box.map(b=>({x:b[0],z:b[1],w:5.6,d:4,a:b[2]}))],cp:BV.duck[1],mid:BV.end,J:BV.farm,far:[BV.wx-3,BV.z2]};
"""
'''+T[j:].replace("quesnoy.mjs","bellevue.mjs").replace("'quesnoy'","'bellevue'")
exec(compile(T,'bel','exec'))
