// Sound devices by the names Windows shows. Two devices with the same name are told apart with a number.
exports.list=async(A,kind)=>{const m=A.mediaDevices||A.default?.mediaDevices,c={};return(await m.enumerateDevices()).filter(d=>d.kind===kind&&d.label).map(d=>{const n=c[d.label]=(c[d.label]||0)+1;return{id:d.deviceId,name:n>1?`${d.label} (${n})`:d.label}})};
