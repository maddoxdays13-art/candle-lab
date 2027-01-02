# Test shot: dumped bags in the woods at golden hour. usage: python forest_test.py out.png [width samples]
import bpy,bmesh,math,random,sys,time,numpy as np
from mathutils import Vector,noise
OUT=sys.argv[1];W=int(sys.argv[2]) if len(sys.argv)>2 else 1920;SPP=int(sys.argv[3]) if len(sys.argv)>3 else 96
random.seed(4);rng=np.random.default_rng(4);t0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;col=sc.collection

# ---- terrain + droplet hydraulic erosion ----
N=193;SIZE=90.0
h=np.array([[noise.fractal((i*.028,j*.028,0),1.0,2.0,6)*2.6 for i in range(N)] for j in range(N)])
for d in range(25000):
    x,y=rng.uniform(1,N-2),rng.uniform(1,N-2);dx=dy=sed=0.0;water=1.0;sp=1.0
    for s in range(40):
        i,j=int(x),int(y);u,v=x-i,y-j
        a,b,c,e=h[j,i],h[j,i+1],h[j+1,i],h[j+1,i+1]
        gx=(b-a)*(1-v)+(e-c)*v;gy=(c-a)*(1-u)+(e-b)*u;old=a*(1-u)*(1-v)+b*u*(1-v)+c*(1-u)*v+e*u*v
        dx=dx*.1-gx*.9;dy=dy*.1-gy*.9;l=math.hypot(dx,dy)
        if l<1e-6:break
        dx/=l;dy/=l;x+=dx;y+=dy
        if not(1<=x<N-2 and 1<=y<N-2):break
        ii,jj=int(x),int(y);uu,vv=x-ii,y-jj
        new=h[jj,ii]*(1-uu)*(1-vv)+h[jj,ii+1]*uu*(1-vv)+h[jj+1,ii]*(1-uu)*vv+h[jj+1,ii+1]*uu*vv
        dh=new-old;cap=max(-dh,.01)*sp*water*4
        if sed>cap or dh>0:
            amt=min(dh,sed) if dh>0 else (sed-cap)*.3;sed-=amt
        else:
            amt=-min((cap-sed)*.3,-dh);sed-=amt
        h[j,i]+=amt*(1-u)*(1-v);h[j,i+1]+=amt*u*(1-v);h[j+1,i]+=amt*(1-u)*v;h[j+1,i+1]+=amt*u*v
        sp=math.sqrt(max(0,sp*sp-dh*4));water*=.98
xs=np.linspace(-SIZE/2,SIZE/2,N)
def height(px,py):
    fx=(px+SIZE/2)/SIZE*(N-1);fy=(py+SIZE/2)/SIZE*(N-1);i=max(0,min(N-2,int(fx)));j=max(0,min(N-2,int(fy)));u,v=fx-i,fy-j
    return float(h[j,i]*(1-u)*(1-v)+h[j,i+1]*u*(1-v)+h[j+1,i]*(1-u)*v+h[j+1,i+1]*u*v)

# ---- PBR materials with surface imperfections ----
def mat(name,c1,c2,scale,rough=(.5,.9),bump=.3,metal=0,sss=0,trans=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;L=nt.links.new;p=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord');n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=8;L(tc.outputs['Object'],n.inputs['Vector'])
    r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.38;r.color_ramp.elements[0].color=(*c1,1);r.color_ramp.elements[1].position=.64;r.color_ramp.elements[1].color=(*c2,1);L(n.outputs['Fac'],r.inputs['Fac']);L(r.outputs['Color'],p.inputs['Base Color'])
    mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=rough[0];mr.inputs['To Max'].default_value=rough[1];L(n.outputs['Fac'],mr.inputs['Value']);L(mr.outputs['Result'],p.inputs['Roughness'])
    n2=nt.nodes.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=scale*6;L(tc.outputs['Object'],n2.inputs['Vector'])
    b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.08;L(n2.outputs['Fac'],b.inputs['Height']);L(b.outputs['Normal'],p.inputs['Normal'])
    p.inputs['Metallic'].default_value=metal
    if sss: p.inputs['Subsurface Weight'].default_value=sss;p.inputs['Subsurface Scale'].default_value=.05
    if trans:  # light passing through thin leaves
        tr=nt.nodes.new('ShaderNodeBsdfTranslucent');L(r.outputs['Color'],tr.inputs['Color']);mx=nt.nodes.new('ShaderNodeMixShader');mx.inputs['Fac'].default_value=trans
        o=nt.nodes['Material Output'];L(p.outputs['BSDF'],mx.inputs[1]);L(tr.outputs['BSDF'],mx.inputs[2]);L(mx.outputs['Shader'],o.inputs['Surface'])
    return m
soil=mat('soil',(.030,.017,.008),(.12,.075,.030),1.7,bump=.9)
bark=mat('bark',(.025,.014,.008),(.11,.062,.032),7,bump=1)
needle=mat('needle',(.018,.050,.016),(.075,.135,.030),3,(.45,.7),sss=.3,trans=.4)
grass=mat('grass',(.085,.135,.020),(.36,.30,.055),1.2,(.4,.65),sss=.3,trans=.55)
leaf=mat('leaf',(.20,.055,.008),(.50,.23,.025),2,(.4,.7),trans=.35)
rock=mat('rock',(.060,.055,.050),(.22,.19,.16),2.5,bump=1)
plastic=mat('plastic',(.006,.006,.008),(.018,.018,.022),3,(.22,.40),bump=.15)   # glossy: fresnel does the rim
paper=mat('paper',(.55,.47,.32),(.75,.68,.52),9,(.6,.9),sss=.15)

def obj(name,verts,faces,m,smooth=False,link=True):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.materials.append(m)
    if smooth:
        for p in me.polygons:p.use_smooth=True
    o=bpy.data.objects.new(name,me)
    if link:col.objects.link(o)
    return o
obj('ground',[(xs[i],xs[j],h[j,i]) for j in range(N) for i in range(N)],[(j*N+i,j*N+i+1,(j+1)*N+i+1,(j+1)*N+i) for j in range(N-1) for i in range(N-1)],soil,True)

def inst(src,px,py,s,rz,dz=0,tilt=0):
    o=bpy.data.objects.new(src.name+'i',src.data);o.location=(px,py,height(px,py)+dz);o.scale=(s,s,s*random.uniform(.85,1.2));o.rotation_euler=(tilt*random.uniform(-1,1),tilt*random.uniform(-1,1),rz);col.objects.link(o);return o
# pine: trunk + whorls of drooping needle sprays
def pine(k):
    v=[];f=[];H=11.0
    for a in range(10):
        q=a/10*6.283;v+=[(math.cos(q)*.24,math.sin(q)*.24,-.3),(math.cos(q)*.03,math.sin(q)*.03,H)]
    f=[(2*a,2*((a+1)%10),2*((a+1)%10)+1,2*a+1) for a in range(10)]
    trunk=obj(f'trunk{k}',v,f,bark,True,False)
    v=[];f=[]
    for w in range(34):
        z=2.2+w*(H-2.2)/34+random.uniform(-.1,.1);R=(H-z)*.27+.25
        for b in range(7):
            q=b/7*6.283+w*.9+random.uniform(-.2,.2);d=Vector((math.cos(q),math.sin(q),0));side=Vector((-d.y,d.x,0));prev=Vector((0,0,z))
            for s in range(1,8):
                p=d*(R*s/7)+Vector((0,0,z-.38*R*(s/7)**1.6))
                for e in (-1,1):
                    for nd in range(3):
                        base=prev.lerp(p,nd/3);tip=base+side*e*random.uniform(.18,.36)*(1-s/11)+d*.12+Vector((0,0,random.uniform(-.09,.05)))
                        n=len(v);v+=[base+d*.035,base-d*.035,tip];f.append((n,n+1,n+2))
                prev=p
    return trunk,obj(f'needles{k}',v,f,needle,False,False)
pines=[pine(k) for k in range(4)]
def clump(name,m,n,hgt,spread):
    v=[];f=[]
    for _ in range(n):
        bx,by=random.gauss(0,spread),random.gauss(0,spread);q=random.uniform(0,6.283);lean=random.uniform(.1,.6);H=hgt*random.uniform(.5,1.2);w=.012;prev=None
        for s in range(4):
            u=s/3;c=Vector((bx+math.cos(q)*lean*H*u*u,by+math.sin(q)*lean*H*u*u,H*u));side=Vector((-math.sin(q),math.cos(q),0))*w*(1-u*.9)
            i=len(v);v+=[c+side,c-side]
            if s:f.append((i-2,i-1,i+1,i))
    return obj(name,v,f,m,False,False)
grasses=[clump(f'g{k}',grass,55,.55,.14) for k in range(4)]
def leafmesh():
    v=[(-.07,0,0),(0,-.04,.012),(.08,0,0),(0,.04,.012)];return obj('lf',v,[(0,1,2,3)],leaf,False,False)
lf=leafmesh()
def blob(name,m,r,rough,freq,sub=5,smooth=True,squash=1.0,knot=False):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r);off=Vector((random.random()*9,)*3)
    for p in bm.verts:
        n=p.co.normalized();k=1+noise.fractal(n*freq+off,1,2,4)*rough
        if knot:  # pinched, tied neck on a bin bag
            up=max(0,n.z-.55)/.45;k*=1-.65*min(1,up*1.6)
            p.co=p.co*k;p.co.z+=r*.75*max(0,up-.45);p.co.z*=squash if p.co.z<0 else 1
        else:
            p.co=p.co*k;p.co.z*=squash
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();me.materials.append(m)
    for p in me.polygons:p.use_smooth=smooth
    return bpy.data.objects.new(name,me)
rocks=[blob(f'rock{k}',rock,.4,.5,1.6,4,False,.6) for k in range(4)]

CAM=Vector((0,-9.5,0))
def clear(px,py): return abs(px)<3.4 and -11<py<5   # keep the sight line to the bags open
cnt=0
while cnt<520:
    px,py=random.uniform(-42,42),random.uniform(-9,44)
    if clear(px,py) or (abs(px)<6 and py<12) or (abs(px-(py+6)*.38)<2.2 and py>0):continue   # last test: gap for the low sun
    tr,nd=random.choice(pines);s=random.uniform(.55,1.25);rz=random.uniform(0,6.28);inst(tr,px,py,s,rz);inst(nd,px,py,s,rz);cnt+=1
for _ in range(9000):
    px,py=random.uniform(-16,16),random.uniform(-9,22)
    if abs(px)<2.1 and -2.4<py<1.6:continue
    if noise.noise((px*.25,py*.25,3))>-.15:inst(random.choice(grasses),px,py,random.uniform(.5,1.15)*(.35 if abs(px)<3.8 and py<-2 else 1),random.uniform(0,6.28))
for _ in range(14000): inst(lf,random.uniform(-9,9),random.gauss(-1,5),random.uniform(.6,1.4),random.uniform(0,6.28),.02,.6)
for _ in range(160): inst(random.choice(rocks),random.uniform(-14,14),random.uniform(-8,20),random.uniform(.15,1.0),random.uniform(0,6.28),0,.4)
for i,(px,py,r) in enumerate([(-.85,0,.52),(.15,.45,.62),(.9,-.25,.45),(.05,-.65,.34)]):
    o=blob(f'bag{i}',plastic,r,.07,3.2,6,True,.8,True);o.location=(px,py,height(px,py)+r*.5);o.rotation_euler=(random.uniform(-.25,.25),random.uniform(-.25,.25),random.uniform(0,6));col.objects.link(o)
    for dz,r1,r2,hh in ((r*.98,r*.10,r*.24,r*.3),):
        k=bpy.data.meshes.new('knot');bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=9,radius1=r1,radius2=r2,depth=hh);bm.to_mesh(k);bm.free();k.materials.append(plastic)
        q=bpy.data.objects.new('knot',k);col.objects.link(q);q.location=(px,py,o.location.z+dz)
for i in range(7):
    px,py=random.uniform(-1.3,1.5),random.uniform(-1.7,-.9);o=obj(f'paper{i}',[(-.16,-.11,0),(.16,-.11,.02),(.16,.11,0),(-.16,.11,.03)],[(0,1,2,3)],paper)
    o.location=(px,py,height(px,py)+.09);o.rotation_euler=(random.uniform(-.2,.2),random.uniform(-.2,.2),random.uniform(0,6))

al=bpy.data.lights.new('key','AREA');al.energy=90;al.color=(1,.75,.5);al.size=2.5
ko=bpy.data.objects.new('key',al);col.objects.link(ko);ko.location=(-3.2,-2.5,height(0,0)+3.2);ko.rotation_euler=(Vector((0,0,height(0,0)+.3))-ko.location).to_track_quat('-Z','Y').to_euler()
# ---- golden hour sun, sky fill, volumetric haze (light shafts + aerial perspective) ----
sun=bpy.data.lights.new('sun','SUN');sun.energy=9;sun.color=(1,.52,.20);sun.angle=math.radians(.8)
so=bpy.data.objects.new('sun',sun);col.objects.link(so)
sun_dir=Vector((.36,.93,.23)).normalized();so.rotation_euler=sun_dir.to_track_quat('Z','Y').to_euler()
f2=bpy.data.lights.new('fill','SUN');f2.energy=1.1;f2.color=(1,.70,.45);fo=bpy.data.objects.new('fill',f2);col.objects.link(fo);fo.rotation_euler=Vector((-.6,-.7,.45)).to_track_quat('Z','Y').to_euler()
wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;nt=wd.node_tree;L=nt.links.new;bg=nt.nodes['Background']
tc=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');L(tc.outputs['Generated'],sp.inputs[0])
rp=nt.nodes.new('ShaderNodeValToRGB');e=rp.color_ramp.elements;e[0].position=0;e[0].color=(1.0,.46,.16,1);e[1].position=.55;e[1].color=(.10,.22,.45,1);m_=rp.color_ramp.elements.new(.18);m_.color=(.85,.55,.38,1)
L(sp.outputs['Z'],rp.inputs['Fac']);L(rp.outputs['Color'],bg.inputs['Color']);bg.inputs['Strength'].default_value=1.0
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,18,5.5));hz=bpy.context.object;hz.scale=(70,64,15)
vm=bpy.data.materials.new('haze');vm.use_nodes=True;nt=vm.node_tree;nt.nodes.remove(nt.nodes['Principled BSDF']);pv=nt.nodes.new('ShaderNodeVolumePrincipled')
pv.inputs['Color'].default_value=(1,.80,.58,1);pv.inputs['Density'].default_value=.011;pv.inputs['Anisotropy'].default_value=.6;nt.links.new(pv.outputs['Volume'],nt.nodes['Material Output'].inputs['Volume']);hz.data.materials.append(vm)

cam=bpy.data.cameras.new('c');cam.lens=36;cam.dof.use_dof=True;cam.dof.focus_distance=7.6;cam.dof.aperture_fstop=1.8
co=bpy.data.objects.new('c',cam);col.objects.link(co);sc.camera=co
co.location=(0,-7.6,height(0,-7.6)+2.5);co.rotation_euler=(Vector((0,0,height(0,0)+.65))-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=SPP;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.02;cy.use_denoising=True
cy.max_bounces=6;cy.diffuse_bounces=3;cy.transparent_max_bounces=8;cy.volume_bounces=1
sc.render.resolution_x=W;sc.render.resolution_y=W*9//16;sc.render.filepath=OUT
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.25
print('BUILD',round(time.time()-t0),flush=True);t1=time.time();bpy.ops.render.render(write_still=True);print('RENDER',round(time.time()-t1))
