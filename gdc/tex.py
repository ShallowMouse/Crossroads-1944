from PIL import Image,ImageOps
import numpy as np,os,glob
A='/home/claude/fps/a/';B='/home/claude/tx2/';O='/home/claude/gdp/tx/'
imp='''[remap]

importer="texture"
type="CompressedTexture2D"

[deps]

source_file="res://tx/%s"

[params]

compress/mode=%d
compress/high_quality=true
compress/lossy_quality=0.9
compress/hdr_compression=1
compress/normal_map=2
compress/channel_pack=0
mipmaps/generate=%s
mipmaps/limit=-1
roughness/mode=0
process/fix_alpha_border=false
process/premult_alpha=false
process/normal_map_invert_y=false
process/hdr_as_srgb=false
process/size_limit=0
detect_3d/compress_to=0
'''
def out(i,n,mode=2,mip='true'):
    f=n+('.png' if i.mode=='RGBA' else '.jpg');i.save(O+f,quality=95,**({'compress_level':1} if f.endswith('png') else {}));open(O+f+'.import','w').write(imp%(f,mode,mip))
F=lambda i:i.transpose(Image.FLIP_TOP_BOTTOM)
for n in['rubble','ashlar','render','brick','setts','road','earth','grass','slate','wood','rubble2','bark','walnut']:
    c=F(Image.open(B+n+'_c.jpg').convert('RGB'));nn=F(Image.open(B+n+'_n.jpg').convert('RGB'));h=F(Image.open(B+n+'_h.jpg').convert('L')).resize(nn.size,Image.LANCZOS)
    out(c,n+'_c');nn=nn.copy();nn.putalpha(h);out(nn,n+'_n')
for n in['leaf_oak','leaf_hed','tuft']:
    d=np.asarray(F(Image.open(A+n+'.png').convert('RGBA'))).astype(float);a=d[...,3:]/255;m=d[d[...,3]>200][:,:3].mean(0);d[...,:3]=np.where(a<.99,d[...,:3]*a+m*(1-a),d[...,:3]);out(Image.fromarray(d.round().astype('u1')),n)
for n in['leaf_oak_n','leaf_hed_n']:out(F(Image.open(A+n+'.jpg').convert('RGB')),n)
for f in glob.glob(A+'v_*.jpg')+glob.glob(A+'p_*.jpg'):out(Image.open(f).convert('RGB'),os.path.basename(f)[:-4])
out(F(Image.open(A+'sky.jpg').convert('RGB')),'sky',0,'false')
for f in glob.glob('/home/claude/gdc/can/*.png'):out(Image.open(f).convert('RGBA'),'can_'+os.path.basename(f)[:-4])
