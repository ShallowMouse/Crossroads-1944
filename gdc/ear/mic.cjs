// The microphone itself, in a process that exists only while the game is listening: when it ends, Windows sees the microphone closed.
const dev=process.argv[2]||null,send=m=>{try{process.connected&&process.send(m,()=>{})}catch(e){}};process.on('error',()=>process.exit());process.on('disconnect',()=>process.exit());
(async()=>{const A=await import('node-web-audio-api');let id;if(dev)id=(await require('./devs.cjs').list(A,'audioinput')).find(d=>d.name===dev)?.id;
 const c=new A.AudioContext({latencyHint:'balanced',sinkId:{type:'none'}}),s=await A.mediaDevices.getUserMedia({audio:{deviceId:id,echoCancellation:false,noiseSuppression:false,autoGainControl:false}}),n=c.createScriptProcessor(1024,1,1);
 n.onaudioprocess=e=>{const d=Float32Array.from(e.inputBuffer.getChannelData(0));let m=0;for(let i=0;i<d.length;i++){const v=d[i];if(v!==v||v>4||v<-4)d[i]=0;else m=Math.max(m,Math.abs(v))}send({d,m})};
 globalThis.keep=[c,s,n];c.createMediaStreamSource(s).connect(n);n.connect(c.destination);await c.resume();send({mic:true,rate:c.sampleRate,miss:!!dev&&!id,dev})})().catch(e=>{send({mic:false,err:String(e&&e.message||e)});setTimeout(()=>process.exit(),200)});
