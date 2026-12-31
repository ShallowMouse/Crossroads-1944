import net from 'net';
/* one local connection to the Godot window: [length][kind][bytes] each way */
const port=+process.env.CR_PORT||+process.argv[2]||0;let sock=null,onmsg=null,back=[];export const ready=new Promise((ok,no)=>{if(!port)return ok(false);sock=net.connect({port,host:'127.0.0.1'},()=>{sock.setNoDelay(true);ok(true)});sock.on('error',e=>{console.error('link',e.message);process.exit(1)});sock.on('close',()=>process.exit(0));
 let buf=Buffer.alloc(0);sock.on('data',d=>{buf=buf.length?Buffer.concat([buf,d]):d;while(buf.length>=4){const n=buf.readUInt32LE(0);if(buf.length<4+n)break;const m=JSON.parse(buf.toString('utf8',4,4+n));buf=buf.subarray(4+n);onmsg?onmsg(m):back.push(m)}})});
export const on=f=>{onmsg=f;for(const m of back)f(m);back=[]};
export function send(kind,...parts){if(!sock)return;let n=0;const P=parts.map(p=>typeof p==='string'?Buffer.from(p,'utf8'):Buffer.from(p.buffer,p.byteOffset,p.byteLength));for(const p of P)n+=p.length;const h=Buffer.alloc(8);h.writeUInt32LE(n,0);h.writeUInt32LE(kind,4);const S=1<<18;if(n<=S){sock.write(Buffer.concat([h,...P]));return}sock.write(h);for(const p of P)for(let i=0;i<p.length;i+=S)sock.write(Buffer.from(p.subarray(i,i+S)))}
export const sendJ=(kind,o)=>send(kind,JSON.stringify(o));
await ready;
