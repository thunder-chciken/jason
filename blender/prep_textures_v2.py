"""Extra textures for v2: warmer oak, linen, wool, boucle, bath tile, mulch, art, rugs."""
import os, numpy as np
from PIL import Image, ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(os.path.dirname(H),"ph_assets"); P=os.path.join(H,"tex_pbr"); T=os.path.join(H,"tex")
def op(t,k,s=1024): return Image.open(f"{A}/{t}/{k}.jpg").convert("RGB").resize((s,s),Image.LANCZOS)
def sv(a,p,q=90): (a if isinstance(a,Image.Image) else Image.fromarray(np.clip(a,0,255).astype(np.uint8))).save(p,quality=q)
def tint(im,mean,contrast=1.0,sat=0.0):
    a=np.asarray(im,float); g=a.mean(-1,keepdims=True); a=g+(a-g)*sat
    return (a-a.mean((0,1)))*contrast+np.array(mean)
def maps(t,n,s=1024):
    op(t,"nor",s).save(f"{P}/{n}_nor.jpg",quality=92); op(t,"rough",512).save(f"{P}/{n}_rough.jpg",quality=88)
sv(tint(op("laminate_floor_02","diff"),(178,146,112),0.95,0.9),f"{P}/oak_diff.jpg",92); maps("laminate_floor_02","oak")
sv(tint(op("rough_linen","diff"),(232,227,217),0.5),f"{P}/linen_diff.jpg"); maps("rough_linen","linen")
sv(tint(op("rough_linen","diff"),(196,186,170),0.6),f"{P}/sofa_diff.jpg")
sv(tint(op("poly_wool_herringbone","diff"),(66,84,104),0.9),f"{P}/duvet_diff.jpg"); maps("poly_wool_herringbone","duvet")
sv(tint(op("curly_teddy_natural","diff"),(226,216,200),0.7,0.6),f"{P}/boucle_diff.jpg"); maps("curly_teddy_natural","boucle")
sv(tint(op("curly_teddy_natural","diff"),(172,92,56),0.8,0.3),f"{P}/rust_diff.jpg")
sv(tint(op("brown_mud_leaves_01","diff"),(78,56,42),0.8,0.5),f"{P}/mulch_diff.jpg"); maps("brown_mud_leaves_01","mulch")
sv(tint(op("long_white_tiles","diff"),(232,232,228),0.7,0.2),f"{P}/bathtile_diff.jpg"); maps("long_white_tiles","bathtile")
g=np.asarray(Image.open(f"{H}/../../mehnert-walkthrough/blender/tex_pbr/grass_diff.jpg").convert("RGB"),float)
N=1024; yy,xx=np.mgrid[0:N,0:N]/N; rng=np.random.default_rng(3)
sv(tint(Image.fromarray(g.astype(np.uint8)),(92,112,52),0.8,0.75),f"{P}/grass_diff.jpg")
# abstract hill prints
def art(seed,sky,cols,sun,name):
    r=np.random.default_rng(seed); a=np.ones((N,N,3))*np.array(sky)
    d=np.hypot(xx-sun[0],yy-sun[1]); a[d<sun[2]]=sun[3]
    for i,c in enumerate(cols):
        h=0.42+0.13*i+sum(r.uniform(.01,.06)/(k)*np.sin(2*np.pi*(k*xx*r.uniform(.5,1.1)+r.random())) for k in (1,2,3))
        a[yy>h]=c
    a+=rng.normal(0,5,(N,N,1)); im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))
    fr=Image.new("RGB",(N,N),(246,244,239)); m=110; fr.paste(im.resize((N-2*m,N-2*m)),(m,m)); fr.resize((768,768)).save(f"{T}/{name}.jpg",quality=90)
art(1,(236,226,208),[(206,170,128),(176,110,72),(92,104,96),(44,62,74)],(.68,.27,.10,(214,120,70)),"art1")
art(5,(222,228,226),[(168,186,184),(112,140,142),(70,98,108),(36,54,70)],(.3,.25,.08,(240,214,160)),"art2")
art(9,(240,232,220),[(222,196,160),(154,160,128),(104,120,92),(62,76,62)],(.55,.3,.13,(226,160,96)),"art3")
# area rugs, mapped 0..1 with a border
def rug(base,line,name,seed):
    n=np.random.default_rng(seed).normal(0,1,(N,N)); n=np.asarray(Image.fromarray((n*30+128).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)),float)-128
    a=np.ones((N,N,3))*np.array(base,float); u,v=np.abs(xx-.5),np.abs(yy-.5); e=np.maximum(u,v)
    pat=(np.abs(((u*8+v*8)%1)-.5)<.07)|(np.abs(((u*8-v*8)%1)-.5)<.07); a[pat&(e<.43)]=line; a[(e>.445)&(e<.458)]=line; a[(e>.468)&(e<.474)]=line
    wear=np.asarray(Image.fromarray((np.random.default_rng(seed+1).random((12,12))*255).astype(np.uint8)).resize((N,N),Image.BICUBIC),float)/255
    a=a*(1)+(np.array(base)-a)*(wear[...,None]*.6); sv(a+n[...,None]*1.1,f"{T}/{name}.jpg")
rug((222,212,196),(120,112,104),"rug1",2); rug((94,110,122),(206,200,188),"rug2",4)
sv(tint(Image.open(f"{H}/../../mehnert-walkthrough/blender/tex/door_stain.jpg").convert("RGB"),(122,78,48),0.8,0.55),f"{T}/door_stain.jpg")
sv(tint(Image.open(f"{H}/../../mehnert-walkthrough/blender/tex/cedar.jpg").convert("RGB"),(150,104,68),0.9,0.7),f"{T}/cedar.jpg")
sv(tint(Image.open(f"{H}/../../mehnert-walkthrough/blender/tex_pbr/walnut_diff.jpg").convert("RGB"),(104,76,56),0.85,0.5),f"{P}/walnut_diff.jpg",92)
w=Image.open(f"{H}/../../mehnert-walkthrough/blender/tex/drywall.jpg").convert("RGB")
sv(tint(w,(229,224,214),1,1),f"{T}/drywall.jpg"); sv(tint(w,(244,243,240),1,1),f"{T}/ceiling.jpg")
