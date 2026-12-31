/* What is heard is played by Godot. Here the sounds are only made, and it is decided what is played, where, how loud and how muffled. */
import{send,sendJ}from'./net.mjs';
const par=v=>({value:v,setTargetAtTime(){},setValueAtTime(){},linearRampToValueAtTime(){},cancelScheduledValues(){}});
class Buf{constructor(n,len,sr){this.numberOfChannels=n;this.length=len;this.sampleRate=sr;this.duration=len/sr;this.ch=Array.from({length:n},()=>new Float32Array(len))}getChannelData(i){return this.ch[i]}}
const node=()=>{const o={connect:n=>n,disconnect(){},start(){},stop(){}};for(const k of['gain','frequency','Q','pan','delayTime','threshold','knee','ratio','attack','release','playbackRate','offset','positionX','positionY','positionZ'])o[k]=par(0);return o};
export class Ctx{constructor(){this.sampleRate=48000;this.destination=node();this.t0=performance.now()}get currentTime(){return(performance.now()-this.t0)/1000}createBuffer(n,len,sr){return new Buf(n,len,sr)}
 async decodeAudioData(b){const A=await import('node-web-audio-api'),c=new A.OfflineAudioContext(1,1,48000),q=await c.decodeAudioData(b),o=new Buf(q.numberOfChannels,q.length,q.sampleRate);for(let i=0;i<o.numberOfChannels;i++)o.ch[i].set(q.getChannelData(i));return o}
 suspend(){Q.push({pause:1})}resume(){Q.push({pause:0})}}
for(const k of['Gain','BiquadFilter','StereoPanner','Panner','BufferSource','Convolver','DynamicsCompressor','Delay','WaveShaper','Oscillator','Analyser'])Ctx.prototype['create'+k]=node;
export const Q=[];let ids=0,plays=0;
/* the samples go over once and are known by number after that */
export function key(b,at=0,dur=0,once=false){let c=b;if(at>0||dur&&dur<b.duration-.02){const k=at.toFixed(3);b.sl??=new Map();c=b.sl.get(k);if(!c){const r=b.sampleRate,a=at*r|0,n=Math.min(b.length-a,dur*r|0);c={sampleRate:r,d:b.ch[0].subarray(a,a+n),length:n};b.sl.set(k,c)}}if(c.id)return c.id;const d=c.d||c.ch[0],n=d.length,p=new Int16Array(n),f=Math.min(400,n>>3);for(let i=0;i<n;i++){let v=d[i];if(i>n-f)v*=(n-i)/f;p[i]=Math.max(-1,Math.min(1,v))*32767}const h=new Uint32Array([++ids,c.sampleRate,n,once?1:0]);send(13,h,p);if(!once)c.id=ids;return ids}
export function play(o){o.i=++plays;for(const k of['v','r','d','f'])if(o[k]!==undefined)o[k]=+o[k].toFixed(4);Q.push(o);return o.i}
export function flushSound(){if(Q.length){sendJ(12,Q);Q.length=0}}
