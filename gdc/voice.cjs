// Makes the soldiers' lines as they are spoken. Runs beside the game in its own process, so a slow line never slows the picture.
const path=require('path'),D=path.join(__dirname,'tts'),port=process.send?{postMessage:m=>process.send(m),on:(k,f)=>process.on('message',d=>f({data:d}))}:null;process.on('disconnect',()=>process.exit());
const reply=(m,t)=>port?port.postMessage(m,t):console.log(m.id,m.err||[m.ms,m.sr,m.pcm.length]);
let tts=null,S=null;const Q=[];let busy=false;
async function pump(){if(busy||!tts)return;busy=true;while(Q.length){Q.sort((a,b)=>(b.hi||0)-(a.hi||0)||a.at-b.at);const q=Q.shift();
  if(!q.hi&&Date.now()-q.at>2200){reply({id:q.id,err:'late'});continue}
  try{const t=Date.now(),g=new S.GenerationConfig({sid:q.sid,speed:q.speed||1.18,numSteps:q.steps||6,extra:{lang:q.lang}}),a=await tts.generateAsync({text:q.text,enableExternalBuffer:false,generationConfig:g});reply({id:q.id,sr:a.sampleRate,ms:Date.now()-t,pcm:Float32Array.from(a.samples)})}catch(e){reply({id:q.id,err:String(e&&e.message||e)})}}busy=false}
async function start(){try{try{require('os').setPriority(10)}catch(e){}S=require('sherpa-onnx-node');const f=n=>path.join(D,n);
  tts=await S.OfflineTts.createAsync({model:{supertonic:{durationPredictor:f('duration_predictor.int8.onnx'),textEncoder:f('text_encoder.int8.onnx'),vectorEstimator:f('vector_estimator.int8.onnx'),vocoder:f('vocoder.int8.onnx'),ttsJson:f('tts.json'),unicodeIndexer:f('unicode_indexer.bin'),voiceStyle:f('voice.bin')},debug:false,numThreads:Math.max(1,Math.min(2,require('os').cpus().length>>1)),provider:'cpu'},maxNumSentences:1});
  if(port)port.postMessage({ready:true});pump();return true}catch(e){if(port)port.postMessage({ready:false,err:String(e&&e.stack||e)});else console.log('FAILED',e);return false}}
if(port)port.on('message',e=>{Q.push({...e.data,at:Date.now()});pump()});
start().then(ok=>{if(!port&&ok){['Machine gun! Second floor window!','Rizzo\'s hit! Get a medic up here!'].forEach((t,i)=>Q.push({id:i,text:t,sid:i,lang:'en',at:Date.now(),hi:1}));Q.push({id:9,text:'Da drüben! Zwei Amerikaner!',sid:12,lang:'de',at:Date.now(),hi:1});pump()}});
