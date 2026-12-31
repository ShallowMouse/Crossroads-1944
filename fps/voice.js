/* ---------- what a man says ----------
   Lines are put together at the moment they are shouted, from what that man knows: who he saw, where, how far, who was hit and where he hurts.
   Americans speak American English and give yards; Germans speak German and give metres. */
const MEN_N={us:['Kowalski','Miller','Hayes','Rizzo','Sullivan','Walker','Novak','Brennan','Carter','Dalton','Schultz','Moretti','Tucker','Flynn','Harris','Becker','Boyd','Ramsey','Gallo','Pruitt'],de:['Weber','Krüger','Hoffmann','Lange','Vogel','Brandt','Richter','Neumann','Schröder','Winkler','Franke','Busch','Keller','Lorenz','Seidel','Otto']};
const US_V=11,DE_V=10;/* voices: 0-10 American, 11-20 German */
const pk=a=>a[Math.random()*a.length|0],mb=(p,a)=>Math.random()<p?pk(a):'';
const cap_=t=>t.replace(/\s+/g,' ').replace(/ ([,.!?])/g,'$1').replace(/([!?.])[!,]+/g,'$1').trim().replace(/(^|[.!?] )([a-zäöü])/g,(m,a,b)=>a+b.toUpperCase());
const NUM=['','one','two','three','four','five','six'],ZAHL=['','einer','zwei','drei','vier','fünf','sechs'];
const YD=[[15,'fifteen','fünfzehn'],[20,'twenty','zwanzig'],[30,'thirty','dreißig'],[40,'forty','vierzig'],[50,'fifty','fünfzig'],[60,'sixty','sechzig'],[75,'seventy-five','siebzig'],[100,'a hundred','hundert'],[150,'a hundred and fifty','hundertfünfzig']];
const PLC={/* spoken place, then the same in German, then the German put into English for the subtitle */
 up:[['upstairs window','second floor window','window up top'],['oben am Fenster','im Fenster, erster Stock'],'in the upstairs window'],
 house:[['in the house','inside that house','in the doorway'],['im Haus','da im Haus','in der Tür'],'in the house'],
 brick:[['in the brick house','by the brick house'],['im Backsteinhaus','am Backsteinhaus'],'at the brick house'],
 stone:[['in the stone house','by that stone house'],['am Steinhaus','im Steinhaus'],'at the stone house'],
 wall:[['behind the wall','by the wall','along that wall'],['hinter der Mauer','an der Mauer'],'behind the wall'],
 ditch:[['in the ditch','down in the ditch'],['im Graben','unten im Graben'],'in the ditch'],
 road:[['in the road','out in the street','crossing the road'],['auf der Straße','mitten auf der Straße'],'in the road'],
 open:[['out front','in the open','up ahead'],['da vorne','im Freien'],'up ahead']};
const DIR={ahead:[['dead ahead','straight ahead','twelve o\'clock'],['geradeaus','direkt vor uns'],'straight ahead'],left:[['on the left','left side','ten o\'clock'],['links','auf der linken Seite'],'on the left'],right:[['on the right','right side','two o\'clock'],['rechts','auf der rechten Seite'],'on the right'],back:[['behind us','back of us'],['hinter uns'],'behind us']};
const WND={c:['chest','die Brust','my chest'],g:['stomach','der Bauch','my stomach'],aL:['arm','mein Arm','my arm'],aR:['arm','mein Arm','my arm'],lL:['leg','mein Bein','my leg'],lR:['leg','mein Bein','my leg'],h:['head','mein Kopf','my head']};
/* c: {n:how many, p:place, d:direction, m:metres, who:name, part:where he is hit, heard:only heard it, g:their weapon, ord:name of the leader} */
const SAY={us:{
 contact(c){const n=c.n||1,w=c.p?pk(PLC[c.p][0]):'',d=c.d?pk(DIR[c.d][0]):'',y=c.m?YD.reduce((a,b)=>abs(b[0]-c.m*1.09)<abs(a[0]-c.m*1.09)?b:a)[1]+' yards':'';const K=n>3?pk(['a whole bunch of \'em','five or six of \'em','Krauts, a lot of \'em']):n>1?pk([NUM[n]+' of \'em',NUM[n]+' Krauts',NUM[n]+' Germans']):pk(['Kraut','I see one','one of \'em','German']);const a=Math.random(),e=mb(.5,['Shoot him!','Hit \'em!','Get on it!','Watch it!','Pour it on!','Keep on him!','Don\'t let him move!']).replace('him',n>1?'them':'him');
  if(c.heard)return pk([`Shots, ${d||'up ahead'}!`,`He's somewhere ${d||'up there'}! Can't see him!`,`Where's that coming from? ${d}!`,`Hear that? ${d}!`]);
  return a<.3?`${K}, ${w||d||'up ahead'}! ${e}`:a<.5?`${d||'there'}! ${K}, ${w||y||'moving'}! ${mb(.4,[e])}`:a<.68?`Contact, ${d||w||'front'}! ${y?y+'!':''} ${e}`:a<.84?`${pk(['There!','Look!','Hey!','Over there!'])} ${w||d||'by the houses'}! ${e}`:`I got ${n>1?'them':'him'}, ${w||d||'up ahead'}${y?', '+y:''}!`},
 mg(c){const w=c.p=='up'?pk(PLC.up[0]):c.p?pk(PLC[c.p][0]):'up ahead',d=c.d?pk(DIR[c.d][0]):'';return pk([`Machine gun! ${w}!`,`Machine gun, ${d||w}! Get down!`,`Machine gun, ${w}${d?', '+d:''}! Stay off the road!`,`See that gun? ${w}! Keep your heads down!`,`He's got the whole street! ${w}!`])},
 reload(){return pk(['Reloading!','I\'m out! Cover me!','Loading! Watch my side!','New clip! Hold on!','I\'m dry! Reloading!','Changing mags!','Cover me, I\'m loading!','Give me a second! Loading!'])},
 nade(){return pk(['Grenade!','Grenade! Move!','Grenade! Get back!','Grenade! Get down!','Potato masher! Move!','Look out! Grenade!'])},
 down(c){const w=c.who;return w?pk([`${w}'s hit!`,`${w}'s down! Get a medic up here!`,`They got ${w}!`,`${w}! Hey, ${w}! Medic!`,`Man down! It's ${w}!`,`Aw, hell, ${w}'s hit!`,`Somebody get to ${w}!`]):pk(['Man down!','We got a man down!','He\'s hit! He\'s hit!','Medic! Man down over here!'])},
 dead(c){const w=c.who||'He';return pk([`${w}'s gone.`,`${w}'s dead. Leave him!`,`We lost ${c.who||'him'}!`])},
 hurt(c){const p=c.part&&WND[c.part]?.[0];if(!p)return pk(['I\'m hit! God, I\'m hit!','Oh, Jesus!','I\'m hit! I\'m hit!','Oh God! Oh God!','They got me!','Damn it! I\'m hit!']);return pk([`My ${p}! Oh God, my ${p}!`,`I'm hit! My ${p}!`,'I\'m hit! God, I\'m hit!',`Oh God, my ${p}!`,'Oh, Jesus!','I\'m hit! I\'m hit!'])},
 medic(c){const p=WND[c.part]?.[0],w=c.near;if(!p)return pk(['Medic! Medic!','Medic! Over here!','Somebody help me!','Don\'t leave me out here!','It hurts! God, it hurts!','Help me! Please!','I\'m bleeding! I can\'t stop it!','Get me out of here!']);return pk(['Medic! Medic!','Medic! Over here!','Somebody help me!',`Oh God, my ${p}! Medic!`,'Don\'t leave me out here!','It hurts! God, it hurts!',c.part[1]=='L'||c.part[1]=='R'?`I can't feel my ${p}!`:'I can\'t breathe!',w?`${w}! ${w}, help me!`:'Help me! Please!','I\'m bleeding! I can\'t stop it!'])},
 weak(){return pk(['I\'m cold... I\'m so cold.','Tell my mother...','Don\'t go... stay here.','Mama... Mama...','I don\'t want to die here.','I can\'t see... I can\'t see.','Oh God... oh God.','Is it bad? It\'s bad, isn\'t it?'])},
 go(c){return pk(['Moving up!','On our way!','Go, go, go!','Let\'s move! Come on!','Okay, moving!','Second squad, on me! Move!','You heard him! Let\'s go!'])},
 hold(){return pk(['Holding here!','Hold it here! Get some cover!','Okay, dig in!','We\'re staying put!','Stay here! Watch your front!'])},
 follow(){return pk(['Right behind you!','With you!','Okay, coming to you!','We\'re on you! Go!'])},
 cover(c){const w=c.p?pk(PLC[c.p][0]):'';return pk(['Covering fire!','Keep their heads down!',`Put some fire ${w||'up there'}!`,'I got you covered! Go!',`Keep shooting! ${w}!`,'Go! I\'ll cover you!','Keep firing! Don\'t let up!'])},
 shell(){return pk(['Incoming!','Incoming! Get down!','Shells! Hit the dirt!','Take cover! Take cover!','Eighty-eights! Get down!'])},
 pinned(c){const d=c.d?pk(DIR[c.d][0]):'';return pk(['I\'m pinned!','I can\'t move! Get him off me!',`They got me pinned! ${d}!`,'Stay low! Stay low!','Too much fire! I can\'t get out!','Somebody hit that guy!'])},
 got(c){return pk(['Got him!','He\'s down!','One down!','Got one! Got one!','That\'s one!','He won\'t get up!'])},
 back(){return pk(['They\'re pulling back!','They\'re running! Keep on \'em!','They\'re falling back! Let\'s go!','Look at \'em go! Move up!'])},
 smoke(){return pk(['Smoke out!','Smoke! Wait for it!','Throwing smoke!'])},
 aid(c){const w=c.who;return pk(['Hold on. I\'ve got you.','Stay with me. Look at me.','You\'re okay. Let me see it.',`Easy, ${w||'buddy'}. Easy.`,'Press here. Press hard.','Hey, hey, eyes open. Look at me.',w?`I got you, ${w}. You\'re going home.`:'You\'re going home, okay?'])},
 friend(){return pk(['Cease fire! That\'s us!','Hey! Watch your fire!','You\'re shooting at us! Cease fire!'])},
 air(){return pk(['Covering fire!','Go! We got you!','Other team, move!','Okay, your turn! Go!','Shift! Shift! We\'re moving!'])},
 radio(c){return pk(['Fire mission. Rounds on the way.','Roger. Fire mission, over.','Shot, over. Rounds on the way.'])}
},de:{
 contact(c){const n=c.n||1,w=c.p?pk(PLC[c.p][1]):'',we=c.p?PLC[c.p][2]:'',d=c.d?pk(DIR[c.d][1]):'',de=c.d?DIR[c.d][2]:'',Y=c.m?YD.reduce((a,b)=>abs(b[0]-c.m)<abs(a[0]-c.m)?b:a):0;const K=n>1?(n>3?'mehrere':ZAHL[n])+' Amerikaner':pk(['ein Amerikaner','Ami','einer']),Ke=n>1?(n>3?'several':NUM[n])+' Americans':'one American';
  if(c.heard)return[`Schüsse, ${d||'da vorne'}!`,`Shots, ${de||'up ahead'}!`];const e=pk([['Feuer!','Fire!'],['Schieß!','Shoot!'],['Drauf!','Hit them!'],['','']]);
  return pk([[`${w||d||'Da vorne'}! ${K}! ${e[0]}`,`${we||de||'Up ahead'}! ${Ke}! ${e[1]}`],[`Da! ${K}, ${w||d||'da drüben'}! ${e[0]}`,`There! ${Ke}, ${we||de||'over there'}! ${e[1]}`],Y?[`Feind, ${d||w||'geradeaus'}, ${Y[2]} Meter!`,`Enemy, ${de||we||'straight ahead'}, ${Y[1]} metres!`]:[`Achtung, ${d||w||'da vorne'}!`,`Look out, ${de||we||'up ahead'}!`],[`Sie kommen! ${d||w}! ${e[0]}`,`They're coming! ${de||we}! ${e[1]}`]])},
 reload(){return pk([['Ich lade nach!','Reloading!'],['Magazin leer! Deckung!','Magazine empty! Cover me!'],['Moment! Ich lade!','Wait! I\'m loading!'],['Munition! Ich brauche Munition!','Ammo! I need ammo!']])},
 nade(){return pk([['Granate!','Grenade!'],['Granate! Deckung!','Grenade! Take cover!'],['Handgranate! Weg da!','Hand grenade! Get away!'],['Achtung, Granate!','Look out, grenade!']])},
 down(c){const w=c.who;return w?pk([[`${w} ist getroffen!`,`${w} is hit!`],[`Sanitäter! ${w} ist verwundet!`,`Medic! ${w} is wounded!`],[`Es hat ${w} erwischt!`,`They got ${w}!`],[`${w}! ${w}, hörst du mich?`,`${w}! ${w}, can you hear me?`]]):pk([['Mann getroffen!','Man hit!'],['Einer von uns ist getroffen!','One of ours is hit!']])},
 dead(c){return pk([[`${c.who||'Er'} ist tot.`,`${c.who||'He'} is dead.`]])},
 hurt(c){const p=WND[c.part];if(!p)return pk([['Ich bin getroffen!','I\'m hit!'],['Verdammt! Ich bin getroffen!','Damn! I\'m hit!'],['Oh mein Gott!','Oh my God!'],['Mich hat\'s erwischt!','They got me!']]);return pk([['Ich bin getroffen!','I\'m hit!'],[`${p[1]}! Verdammt, ${p[1]}!`,`${p[2]}! Damn, ${p[2]}!`],['Verdammt! Ich bin getroffen!','Damn! I\'m hit!'],['Mein Gott! Ich bin getroffen!','My God! I\'m hit!']])},
 medic(c){const p=WND[c.part];if(!p)return pk([['Sanitäter! Sanitäter!','Medic! Medic!'],['Hilfe! Helft mir!','Help! Help me!'],['Lasst mich nicht hier liegen!','Don\'t leave me lying here!'],['Es tut so weh!','It hurts so much!'],['Bitte, helft mir!','Please, help me!']]);return pk([['Sanitäter! Sanitäter!','Medic! Medic!'],['Hilfe! Helft mir!','Help! Help me!'],[`${p[1]}! Oh Gott, ${p[1]}!`,`${p[2]}! Oh God, ${p[2]}!`],['Lasst mich nicht hier liegen!','Don\'t leave me lying here!'],['Es tut so weh!','It hurts so much!'],c.near?[`${c.near}! Hilf mir!`,`${c.near}! Help me!`]:['Bitte, helft mir!','Please, help me!']])},
 weak(){return pk([['Mir ist kalt... so kalt.','I\'m cold... so cold.'],['Mutter... Mutter...','Mother... Mother...'],['Ich will nicht sterben.','I don\'t want to die.'],['Ich sehe nichts mehr.','I can\'t see any more.'],['Oh Gott... oh Gott.','Oh God... oh God.']])},
 cover(c){const w=c.p?pk(PLC[c.p][1]):'';return pk([['Gib mir Deckung!','Cover me!'],['Weiter feuern!','Keep firing!'],['Dauerfeuer! Los!','Continuous fire! Go!'],['Haltet sie unten!','Keep them down!'],w?[`Feuer! ${w}!`,`Fire! ${PLC[c.p][2]}!`]:['Feuer frei!','Open fire!']])},
 shell(){return pk([['Achtung! Artillerie!','Look out! Artillery!'],['Granatwerfer! Volle Deckung!','Mortars! Take cover!'],['Deckung! Alles runter!','Cover! Everybody down!']])},
 pinned(c){return pk([['Kopf runter!','Heads down!'],['Unten bleiben!','Stay down!'],['Ich komme hier nicht weg!','I can\'t get out of here!'],['Die haben uns festgenagelt!','They\'ve got us pinned!']])},
 back(){return pk([['Zurück! Alle zurück!','Back! Everyone back!'],['Wir müssen hier weg! Zurück!','We have to get out of here! Back!'],['Absetzen! Los, zurück!','Fall back! Go, back!']])},
 go(){return pk([['Vorwärts! Los, los!','Forward! Go, go!'],['Auf, auf! Vorwärts!','Up, up! Forward!'],['Mir nach! Los!','Follow me! Go!']])},
 got(){return pk([['Ich hab ihn!','I got him!'],['Einer weniger!','One less!'],['Getroffen!','Hit!']])},
 yieldd(){return pk([['Nicht schießen! Ich ergebe mich!','Don\'t shoot! I surrender!'],['Nicht schießen! Bitte!','Don\'t shoot! Please!'],['Kamerad! Nicht schießen!','Comrade! Don\'t shoot!'],['Ich ergebe mich! Ich ergebe mich!','I surrender! I surrender!']])},
 aid(c){return pk([['Ich hab dich. Halt durch.','I\'ve got you. Hang on.'],['Ganz ruhig. Sieh mich an.','Easy. Look at me.'],[`Bleib wach${c.who?', '+c.who:''}. Bleib bei mir.`,`Stay awake${c.who?', '+c.who:''}. Stay with me.`]])},
 friend(){return[['Feuer einstellen! Das sind wir!','Cease fire! That\'s us!']][0]}
}};
/* a fresh line, not one heard lately; [spoken, English for the subtitle or ''] */
const said=[];function compose(f,key,c={}){const m=SAY[f][key];if(!m)return null;let r;for(let i=0;i<9;i++){const q=m(c);r=Array.isArray(q)?[cap_(q[0]),cap_(q[1])]:[cap_(q),''];if(!said.includes(r[0]))break}said.push(r[0]);if(said.length>70)said.shift();return r}
