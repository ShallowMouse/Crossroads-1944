# bakes the sky light for every map: dump_<name>.json comes from window.DUMP in the logic
import json,struct,sys,numpy as np,subprocess
subprocess.run('gcc -O3 -march=native -ffast-math -o /tmp/bake /home/claude/src/bake.c -lm -lpthread',shell=True,check=True)
for m,o_ in(('core','vis'),('quesnoy','vis18'),('drop','vis44')):
    if len(sys.argv)>1 and m not in sys.argv[1:]:continue
    d=json.load(open(f'/tmp/dump_{m}.json'));T=[]
    for k,x,y,z,s in d['t']:
        r,h,o={'oak':(3.4,6.6,.22),'elm':(3.0,8.,.22),'apple':(1.9,3.0,.35),'bush':(1.1,1.5,1.1)}[k];T.append((x,y+h*s,z,r*s,o))
    R=[(x,y,z,np.cos(a),np.sin(a),w,dd,h) for x,y,z,a,w,dd,h in d['r']]
    with open('/tmp/bake.in','wb') as f:
        f.write(struct.pack('<5i3f',len(d['b']),len(R),len(T),d['H'][3],d['H'][4],*d['H'][:3]));[f.write(np.array(q,'<f4').tobytes()) for q in(d['b'],R,T,d['h'])]
    subprocess.run(['/tmp/bake','/tmp/bake.in',f'/home/claude/fps/a/{o_}.bin'],check=True,stderr=subprocess.DEVNULL)
    b=np.fromfile(f'/home/claude/fps/a/{o_}.bin','u1');h=b[:32].view('<f4');X,Y,Z=map(int,h[:3]);v=b[32:].reshape(Z,Y,X,4);print(m,v[...,0].mean((0,2)))
    from PIL import Image;Image.fromarray(v[:,3,:,0]).save(f'/tmp/vis_{m}.png')
