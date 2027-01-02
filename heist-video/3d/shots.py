# 11 hero shots (the forest is forest_test.py). usage: python shots.py name outfile width samples
import bpy,bmesh,math,random,sys,numpy as np
from mathutils import Vector,noise
NAME,OUT,W,SPP=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;col=sc.collection
V=Vector
def mat(name,c1,c2=None,scale=3,rough=(.5,.8),bump=.25,metal=0,sss=0,emit=None,es=0,glass=False,ior=1.45,alpha=1):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;L=nt.links.new;p=nt.nodes['Principled BSDF'];c2=c2 or c1
    tc=nt.nodes.new('ShaderNodeTexCoord');n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=8;L(tc.outputs['Object'],n.inputs['Vector'])
    r=nt.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.38;e[0].color=(*c1,1);e[1].position=.64;e[1].color=(*c2,1);L(n.outputs['Fac'],r.inputs['Fac']);L(r.outputs['Color'],p.inputs['Base Color'])
    mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=rough[0];mr.inputs['To Max'].default_value=rough[1];L(n.outputs['Fac'],mr.inputs['Value']);L(mr.outputs['Result'],p.inputs['Roughness'])
    if bump:
        n2=nt.nodes.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=scale*7;L(tc.outputs['Object'],n2.inputs['Vector'])
        b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.03;L(n2.outputs['Fac'],b.inputs['Height']);L(b.outputs['Normal'],p.inputs['Normal'])
    p.inputs['Metallic'].default_value=metal;p.inputs['IOR'].default_value=ior;p.inputs['Alpha'].default_value=alpha
    if sss:p.inputs['Subsurface Weight'].default_value=sss;p.inputs['Subsurface Scale'].default_value=.08
    if emit:p.inputs['Emission Color'].default_value=(*emit,1);p.inputs['Emission Strength'].default_value=es
    if glass:p.inputs['Transmission Weight'].default_value=1
    return m
def link(name,me,m,smooth=False):
    me.materials.append(m)
    for p in me.polygons:p.use_smooth=smooth
    o=bpy.data.objects.new(name,me);col.objects.link(o);return o
def box(x,y,z,sx,sy,sz,m,bev=0,rz=0,rx=0,ry=0):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=3,affect='EDGES',profile=.5)
    me=bpy.data.meshes.new('b');bm.to_mesh(me);bm.free();o=link('b',me,m);o.location=(x,y,z);o.rotation_euler=(rx,ry,rz);return o
def cyl(x,y,z,r,h,m,axis='z',r2=None,seg=48,smooth=True):
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h)
    me=bpy.data.meshes.new('c');bm.to_mesh(me);bm.free();o=link('c',me,m)
    o.location=(x,y,z);o.rotation_euler={'z':(0,0,0),'x':(0,math.pi/2,0),'y':(math.pi/2,0,0)}[axis]
    if smooth:
        for p in me.polygons:p.use_smooth=len(p.vertices)==4
    return o
def torus(x,y,z,R,r,m):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,location=(x,y,z),rotation=(math.pi/2,0,0),major_segments=64,minor_segments=16);o=bpy.context.object;o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=True
    return o
def blob(x,y,z,r,m,rough=.1,freq=1.5,sq=(1,1,1),sub=5,smooth=True):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r);off=V((random.random()*9,)*3)
    for p in bm.verts:
        p.co*=1+noise.fractal(p.co.normalized()*freq+off,1,2,4)*rough
    bmesh.ops.scale(bm,vec=sq,verts=bm.verts);me=bpy.data.meshes.new('s');bm.to_mesh(me);bm.free();o=link('s',me,m,smooth);o.location=(x,y,z);return o
def light(kind,loc,energy,color,size=1,to=None,spot=50,blend=.4):
    l=bpy.data.lights.new('l',kind);l.energy=energy;l.color=color
    if kind=='AREA':l.size=size
    if kind=='SPOT':l.spot_size=math.radians(spot);l.spot_blend=blend;l.shadow_soft_size=size*.1
    if kind=='POINT':l.shadow_soft_size=size*.1
    if kind=='SUN':l.angle=math.radians(1)
    o=bpy.data.objects.new('l',l);col.objects.link(o);o.location=loc
    if to is not None:o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def sky(bottom,mid,top,strength=1):
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;L=nt.links.new;bg=nt.nodes['Background']
    tc=nt.nodes.new('ShaderNodeTexCoord');s=nt.nodes.new('ShaderNodeSeparateXYZ');L(tc.outputs['Generated'],s.inputs[0]);r=nt.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements
    e[0].position=0;e[0].color=(*bottom,1);e[1].position=.6;e[1].color=(*top,1);k=r.color_ramp.elements.new(.15);k.color=(*mid,1);L(s.outputs['Z'],r.inputs['Fac']);L(r.outputs['Color'],bg.inputs['Color']);bg.inputs['Strength'].default_value=strength
def haze(center,size,density,color=(1,1,1),aniso=.5):
    o=box(*center,*size,mat('tmp',(0,0,0)));o.data.materials.clear()
    m=bpy.data.materials.new('h');m.use_nodes=True;nt=m.node_tree;nt.nodes.remove(nt.nodes['Principled BSDF']);p=nt.nodes.new('ShaderNodeVolumePrincipled')
    p.inputs['Color'].default_value=(*color,1);p.inputs['Density'].default_value=density;p.inputs['Anisotropy'].default_value=aniso;nt.links.new(p.outputs['Volume'],nt.nodes['Material Output'].inputs['Volume']);o.data.materials.append(m)
def camera(frm,to,lens=35,f=None):
    c=bpy.data.cameras.new('c');c.lens=lens;o=bpy.data.objects.new('c',c);col.objects.link(o);sc.camera=o;o.location=frm;o.rotation_euler=(V(to)-V(frm)).to_track_quat('-Z','Y').to_euler()
    if f:c.dof.use_dof=True;c.dof.aperture_fstop=f;c.dof.focus_distance=(V(to)-V(frm)).length

steel=mat('steel',(.22,.24,.27),(.42,.45,.50),2,(.22,.5),.12,metal=1)
dark=mat('dark',(.03,.033,.04),(.08,.085,.1),3,(.3,.6),.2,metal=1)
brass=mat('brass',(.55,.33,.08),(.9,.62,.2),5,(.2,.45),.15,metal=1)
gold=mat('gold',(1.0,.60,.12),(1.0,.74,.28),9,(.12,.32),.08,metal=1)
gem=mat('gem',(.92,.97,1),(1,1,1),1,(0,0),0,glass=True,ior=2.42)
concrete=mat('concrete',(.12,.11,.10),(.26,.24,.22),1.5,(.6,.95),.8)
floor_=mat('floor',(.05,.05,.055),(.17,.16,.15),.8,(.08,.4),.15)
paper=mat('paper',(.55,.46,.30),(.78,.70,.52),4,(.6,.9),.3,sss=.1)
wood=mat('wood',(.035,.014,.005),(.15,.065,.022),2.2,(.2,.55),.2)
black=mat('black',(.006,.006,.007),(.02,.02,.022),5,(.25,.5),.2)
cash=mat('cash',(.10,.22,.10),(.30,.42,.24),8,(.6,.8),.2)

def diamond(x,y,z,s,rz=0,tilt=0):
    n=16;v=[];ring=lambda r,h,o:[(math.cos((i+o)/n*6.2832)*r,math.sin((i+o)/n*6.2832)*r,h) for i in range(n)]
    v=ring(.55,.42,0)+ring(1.0,.08,.5)+ring(1.0,0,.5)+[(0,0,-.86),(0,0,.42)]
    f=[]
    for i in range(n):
        j=(i+1)%n;f+=[(i,n+i,j),(j,n+i,n+j),(n+i,2*n+i,2*n+j,n+j),(2*n+i,3*n,2*n+j),(i,j,3*n+1)]
    me=bpy.data.meshes.new('d');me.from_pydata(v,[],f);o=link('d',me,gem);o.location=(x,y,z);o.scale=(s,)*3;o.rotation_euler=(tilt,tilt*.5,rz);return o
def goldbar(x,y,z,rz):
    v=[(-.17,-.07,0),(.17,-.07,0),(.17,.07,0),(-.17,.07,0),(-.14,-.05,.06),(.14,-.05,.06),(.14,.05,.06),(-.14,.05,.06)]
    f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me=bpy.data.meshes.new('g');me.from_pydata(v,[],f);o=link('g',me,gold);o.location=(x,y,z);o.rotation_euler.z=rz

def box_wall(y,cols,rows,bw,bh,z0,opened):
    for r in range(rows):
        for k in range(cols):
            x=(k-(cols-1)/2)*bw;z=z0+r*bh
            if random.random()<opened:
                box(x,y+.25,z,bw*.92,.02,bh*.9,black)
                a=random.uniform(1.6,2.4);hx=x-bw*.46
                box(hx+math.cos(a)*bw*.46,y-math.sin(a)*bw*.46,z,bw*.9,.04,bh*.9,steel,.008,rz=-a)
            else:
                box(x,y,z,bw*.93,.1,bh*.91,steel,.012);cyl(x+bw*.22,y-.065,z,.028,.04,brass,'y');box(x-bw*.14,y-.056,z,bw*.28,.012,.05,brass,.004)
def vault_door(cx,cy,cz,R,ang):
    # round door hinged at left edge
    hx=cx-R
    P=lambda dx,dy:(hx+math.cos(ang)*(R+dx)+math.sin(ang)*dy,cy-math.sin(ang)*(R+dx)+math.cos(ang)*dy)
    def c(dx,dy,dz,r,d,m):
        x,y=P(dx,dy);o=cyl(x,y,cz+dz,r,d,m,'y');o.rotation_euler=(math.pi/2,0,-ang)
    c(0,0,0,R,.42,steel);c(0,-.25,0,R*.82,.12,dark);c(0,-.33,0,R*.62,.08,steel);c(0,-.45,0,R*.14,.2,brass)
    for i in range(16):
        q=i/16*6.2832;c(math.cos(q)*R*.91,-.24,math.sin(q)*R*.91,.07,.08,brass)
    x,y=P(0,-.55);t=torus(x,y,cz,R*.36,.045,brass);t.rotation_euler=(math.pi/2,0,-ang)
    for i in range(3):
        q=i/3*math.pi
        x,y=P(0,-.55);o=box(x,y,cz,R*.76,.06,.06,brass,.02,rz=-ang,ry=q)
def vault_room(opened=.55):
    box(0,0,-.1,16,16,.2,floor_);box(0,3.6,2.2,9,.3,4.6,concrete);box(-4.4,0,2.2,.3,8,4.6,concrete);box(4.4,0,2.2,.3,8,4.6,concrete);box(0,0,4.6,9,8,.2,concrete)
    box_wall(3.2,16,9,.5,.34,.35,opened)
def loot(n=1.0,cx=0,cy=1.2,sx=2.6,sy=1.4):
    for _ in range(int(220*n)):diamond(random.gauss(cx,sx*.55),random.gauss(cy,sy*.5),.035,random.uniform(.018,.05),random.random()*6,random.uniform(-.9,.9))
    for _ in range(int(26*n)):goldbar(random.gauss(cx,sx*.6),random.gauss(cy,sy*.6),.0,random.random()*6)
    for _ in range(int(70*n)):box(random.gauss(cx,sx*.6),random.gauss(cy,sy*.6),random.uniform(.005,.05),.34,.15,.012,cash,rz=random.random()*6)
    for _ in range(int(9*n)):
        x,y=random.uniform(-sx,sx),cy+random.uniform(-sy,sy*.6);box(x,y,.08,.55,.42,.14,dark,.015,rz=random.random()*6)

def s_door():
    # corridor wall with round opening, door swung open, lit vault behind
    box(0,0,-.1,16,18,.2,floor_)
    for i in range(72):
        q=i/72*6.2832;r=2.45;box(math.cos(q)*r,0,2.0+math.sin(q)*r,.5,.6,.36,steel,.03,ry=-q)
    for x in(-5.3,5.3):box(x,0,2.5,5,.5,6,concrete)
    box(0,0,5.6,6,.5,1.8,concrete)
    box_wall(4.6,14,10,.42,.32,.4,.6);loot(.6,0,2.6,1.6,1.2)
    vault_door(-.6,-.5,2.0,1.9,2.55)
    light('AREA',(0,2.4,3.9),260,(1,.72,.38),2,(0,3.5,1));light('AREA',(2.8,-3.5,3.5),90,(.45,.6,1),1.5,(0,0,1.5));light('SPOT',(-1.5,-5,4),300,(1,.9,.75),2,(-2,0,1.5),45)
    haze((0,0,2.5),(12,14,6),.028,(.8,.85,1));sky((.004,.005,.008),(.004,.005,.008),(.004,.005,.008));camera((1.0,-7.2,2.0),(-.5,0,1.9),34,2.8)
def s_loot():
    vault_room(.7);loot(1.5,0,.6,2,1.2)
    light('AREA',(-2,-1,3.4),120,(1,.75,.45),1.2,(0,1,0));light('AREA',(3,1,2.5),70,(.4,.6,1),1,(0,1.5,.3));light('SPOT',(.5,-2,3),220,(1,.92,.8),1,(0,.8,0),38)
    sky((.003,.003,.005),(.003,.003,.005),(.003,.003,.005));camera((-1.0,-2.5,1.15),(.2,1.0,.18),40,1.8)
def s_flash():
    vault_room(.4);loot(.7)
    for x,y in((-1.5,-.2),(1.25,.4)):
        cyl(x,y,.62,.19,1.25,black,r2=.27);blob(x,y,1.47,.17,black,.02)
        cyl(x,y,1.28,.33,.18,black,r2=.14)
    light('SPOT',(-1.3,.05,1.2),3500,(1,.93,.8),.4,(1.2,3.2,1.9),28,.3);light('SPOT',(1.05,.5,1.25),2400,(.85,.92,1),.4,(-2.2,3.2,1.2),24,.3);light('AREA',(0,-3,3),55,(.3,.45,1),2,(0,2,1))
    haze((0,1,2),(8.4,6,4),.045,(.85,.9,1),.6);sky((0,0,0),(0,0,0),(0,0,0));camera((.3,-3.6,1.7),(0,2.4,1.35),32,2.8)
def s_camera():
    vault_room(0);vault_door(0,2.5,1.75,1.55,0)
    # tiny hidden camera in a fitting above the door
    box(.2,1.2,3.75,.8,.45,.34,dark,.03);cyl(.2,.95,3.68,.085,.1,black,'y');torus(.2,.9,3.68,.095,.018,steel);blob(.2,.89,3.68,.055,mat('lens',(.02,.05,.08),rough=(0,.05),bump=0,metal=1),0)
    blob(.44,.96,3.78,.018,mat('led',(1,0,0),emit=(1,.02,0),es=60),0)
    for i in range(14):box(.2+math.sin(i*.4)*.25,1.35+i*.07,3.95+i*.02,.03,.09,.03,black)
    light('AREA',(-1.8,-.4,3.2),70,(1,.72,.42),.7,(0,2,2.2));light('AREA',(2.2,0,4.2),35,(.35,.55,1),.6,(.2,1.2,3.6))
    haze((0,1,2.3),(8.4,6,4.4),.03);sky((0,0,0),(0,0,0),(0,0,0));camera((1.5,-1.35,3.35),(.05,1.5,3.15),40,2.0)
def windows(cx,y,w,h,z0,lit,face=-1):
    warm=mat('win',(1,.6,.2),emit=(1,.55,.18),es=4,bump=0);glassm=mat('pane',(.02,.03,.05),rough=(.03,.12),bump=0,metal=.6)
    nx=int(w/.9);nz=int((h-1.2)/1.15)
    for i in range(nx):
        for j in range(nz):
            x=cx+(i-(nx-1)/2)*.9;z=z0+1.9+j*1.15
            box(x,y,z,.5,.08,.75,warm if random.random()<lit else glassm);box(x,y-.04,z-.43,.66,.16,.07,concrete,.01);box(x,y-.06,z,.035,.03,.75,dark)
def brick(i):
    c=[((.16,.045,.025),(.36,.12,.055)),((.30,.22,.13),(.55,.42,.25)),((.12,.10,.09),(.24,.20,.17)),((.34,.30,.24),(.62,.56,.46))][i%4]
    return mat(f'brick{i}',*c,6,(.65,.9),.7)
def lamp(x,y,on=True):
    cyl(x,y,1.6,.05,3.2,dark);blob(x,y,3.3,.14,mat('bulb',(1,.7,.3),emit=(1,.65,.25),es=25 if on else 0,bump=0),0)
    if on:light('POINT',(x,y-.2,3.2),35,(1,.65,.3),1)
def street(golden):
    box(0,20,-.1,60,80,.2,mat('road',(.03,.03,.033),(.09,.085,.08),.7,(.12,.55),.4))
    for s in(-1,1):box(s*5.4,20,.06,3,80,.14,concrete,.03)
    for s in(-1,1):
        y=-2;i=0
        while y<46:
            w=random.uniform(3,5);h=random.uniform(6,11);m=brick(random.randrange(4)+ (0 if s<0 else 4))
            x=s*(8.6);box(x,y+w/2,h/2,3,w-.08,h,m,.05)
            # facade facing the street
            warm=mat('w',(1,.6,.2),emit=(1,.55,.18),es=3,bump=0);pane=mat('p',(.02,.03,.05),rough=(.03,.1),bump=0,metal=.7)
            for a in range(int(w/.95)):
                for b in range(int((h-1)/1.3)):
                    box(x-s*1.52,y+.6+a*.95,1.3+b*1.3,.06,.55,.8,warm if random.random()<.25 else pane);box(x-s*1.58,y+.6+a*.95,.86+b*1.3,.18,.7,.07,concrete,.01)
            box(x-s*.1,y+w/2,h+.12,3.4,w,.24,dark,.04);y+=w;i+=1
    for y in(3,11,19,27,35):lamp(-4.1,y,not golden or y<15);lamp(4.1,y+4,not golden)
def s_district():
    street(True)
    for _ in range(9):
        x=random.uniform(-5,5);y=random.uniform(6,26);cyl(x,y,.75,.17,1.1,black,r2=.12);blob(x,y,1.5,.16,black,0)
    sky((1,.42,.14),(.75,.5,.4),(.08,.18,.42),.9);light('SUN',(0,0,10),5,(1,.50,.18),to=(-.28,-1,9.7));haze((0,24,6),(30,60,14),.014,(1,.75,.5),.65)
    camera((-1.2,-6,2.3),(0.3,14,3.2),30,3.5)
def s_center():
    street(False)
    box(0,27,6,12,3,12,mat('stone',(.16,.15,.14),(.34,.31,.27),3,(.5,.8),.6),.08);windows(0,25.45,11,12,0,.3)
    box(0,25.35,1.1,2.2,.2,2.2,black,.02);box(0,25.0,2.45,3.4,1,.18,brass,.04)
    for x in(-1.35,1.35):box(x,25.3,1.2,.3,.35,2.4,steel,.04)
    light('AREA',(0,23.5,3),180,(1,.72,.4),2,(0,25.5,1));sky((.16,.09,.12),(.05,.07,.16),(.006,.01,.035));light('SUN',(0,0,9),.5,(.4,.55,1),to=(3,8,0))
    haze((0,20,6),(30,50,14),.016,(.7,.75,1),.4);camera((-2.6,5,1.7),(0,26,5.2),32,4)
def tree(x,y,z,r,m,trunk):
    cyl(x,y,z/2,r*.09,z,trunk,r2=r*.05)
    leaves=[]
    v=[(-.09,0,0),(0,-.05,.015),(.1,0,0),(0,.05,.015)];me=bpy.data.meshes.new('lf');me.from_pydata(v,[],[(0,1,2,3)]);me.materials.append(m)
    for i in range(int(1500*r)):
        d=V((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized()*r*random.random()**.4
        o=bpy.data.objects.new('l',me);col.objects.link(o);o.location=(x+d.x,y+d.y,z+d.z*.8);o.rotation_euler=(random.random()*6,random.random()*6,random.random()*6)
def tufts(n,x0,x1,y0,y1,m,h=.3):
    v=[];f=[]
    for _ in range(45):
        bx,by=random.gauss(0,.12),random.gauss(0,.12);q=random.random()*6.28;H=h*random.uniform(.5,1.2);i=len(v)
        v+=[(bx-.012,by,0),(bx+.012,by,0),(bx+math.cos(q)*H*.4,by+math.sin(q)*H*.4,H)];f.append((i,i+1,i+2))
    me=bpy.data.meshes.new('t');me.from_pydata(v,[],f);me.materials.append(m)
    for _ in range(n):
        o=bpy.data.objects.new('t',me);col.objects.link(o);o.location=(random.uniform(x0,x1),random.uniform(y0,y1),0);o.rotation_euler.z=random.random()*6
def s_garden():
    box(0,5,-.1,30,30,.2,mat('lawn',(.008,.02,.008),(.03,.055,.02),3,(.6,.9),.8));green=mat('leaf',(.02,.06,.03),(.07,.15,.06),2,(.35,.6),.2,sss=.2)
    tufts(1400,-7,7,-4,9,green,.35)
    for i in range(6):box(random.uniform(-.25,.25),-2.6+i*1.5,.03,.9,.7,.08,concrete,.04,rz=random.uniform(-.2,.2))
    for s in(-1,1):box(s*6.6,6,3,1,22,6,brick(2+s),.05)
    box(0,11,4,14,1,8,brick(0),.05);windows(0,10.45,12,8,0,.07);box(0,10.4,1.1,1.3,.15,2.2,black,.02);box(0,10.35,2.35,1.7,.25,.12,steel,.02)
    for x,y,r in((-3.6,4.5,1.5),(3.8,6.5,1.7),(-4.6,8.5,1.2),(4.5,1.5,1.1)):tree(x,y,2.4,r,green,wood)
    for x in(-5,-4,4,5):
        for i in range(3):blob(x+random.random(),i*3,.35,.55,green,.5,2.5,sub=4,smooth=False)
    light('SUN',(0,0,9),1.6,(.42,.56,1),to=(4,5,2));light('POINT',(0,10,2.7),60,(1,.6,.25),1);sky((.03,.04,.08),(.02,.035,.09),(.004,.008,.03))
    haze((0,5,3),(13,18,8),.035,(.6,.7,1),.55);camera((.5,-5.5,1.6),(0,8,1.9),30,3)
def s_car():
    box(0,30,-.1,9,90,.2,mat('asphalt',(.012,.012,.014),(.05,.048,.046),5,(.25,.7),.6))
    for i in range(30):box(0,i*3,.011,.14,1.5,.005,paper)
    soil=mat('verge',(.02,.015,.008),(.07,.05,.02),1,(.8,1),.9)
    for s in(-1,1):box(s*30,30,-.12,51,90,.2,soil)
    g=mat('dry',(.10,.11,.02),(.35,.27,.06),2,(.5,.7),0,sss=.2);tufts(2200,4.6,11,-6,30,g);tufts(2200,-11,-4.6,-6,30,g)
    green=mat('leaf2',(.015,.035,.012),(.05,.09,.03),2,(.5,.7),.1,sss=.2)
    for i in range(34):
        s=random.choice((-1,1));x=s*random.uniform(7,18);y=random.uniform(2,55)
        cyl(x,y,.6,.18,1.2,wood);
        for k in range(4):cyl(x,y,1.8+k*1.0,1.5-k*.32,1.6,green,r2=0,seg=11,smooth=False)
    for x,y,r in((-40,85,13),(-12,95,18),(25,90,14),(50,80,17)):blob(x,y,-3,r,mat('hill',(.03,.04,.05),(.07,.08,.09),.2,(.9,1),.3),.35,1.2,(1.6,1,.8))
    paint=mat('paint',(.02,.035,.09),(.025,.045,.11),30,(.08,.16),.02,metal=.85)
    cx,cy=1.7,5.0
    box(cx,cy,.68,1.85,4.3,.55,paint,.22);box(cx,cy+.15,1.17,1.65,2.2,.55,paint,.26);box(cx,cy+.15,1.2,1.68,1.85,.36,mat('wg',(.01,.015,.02),rough=(0,.04),bump=0,metal=.8),.1)
    for x in(-.9,.9):
        for y in(-1.4,1.45):cyl(cx+x,cy+y,.38,.39,.28,black,'x');cyl(cx+x*1.13,cy+y,.38,.22,.06,steel,'x')
    red=mat('tail',(1,0,0),emit=(1,.03,0),es=12,bump=0)
    for x in(-.62,.62):box(cx+x,cy-2.17,.76,.42,.05,.15,red,.02)
    box(cx,cy-2.17,.72,.5,.03,.13,paper)
    sky((1,.38,.16),(.80,.42,.42),(.07,.13,.38),.9);light('SUN',(0,0,9),4,(1,.48,.22),to=(-.35,-1,8.75));haze((0,35,5),(50,80,12),.010,(1,.68,.55),.6)
    camera((-1.9,-3.4,1.55),(1.0,8,1.1),36,2.2)
def text3d(s,x,y,z,size,m,rz=0):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.size=size;c.align_x='CENTER';o=bpy.data.objects.new('t',c);col.objects.link(o);o.location=(x,y,z);o.rotation_euler.z=rz;c.materials.append(m);return o
def s_desk():
    box(0,0,-.1,6,4,.2,wood,.02);ink=mat('ink',(.01,.008,.006),rough=(.4,.6),bump=0)
    box(-.35,0,.01,.9,1.2,.012,paper,rz=.1);text3d('INVOICE',-.39,.42,.02,.13,ink,.1);text3d('L. NOTARBARTOLO',-.34,.2,.02,.075,ink,.1)
    for i in range(9):box(-.33+i*.006,.03-i*.065,.018,.65-random.random()*.2,.012,.002,ink,rz=.1)
    box(.56,.36,.04,.78,.5,.035,paper,.006,rz=-.22);text3d('ANTWERP\nDIAMOND CENTER',.55,.39,.062,.066,ink,-.22)
    box(.85,-.38,.06,.62,.36,.09,black,.02,rz=.3)
    for x in(-.14,.14):cyl(.85+x*.95,-.38+x*.3,.115,.07,.012,steel)
    for i in range(14):
        v=[(random.uniform(-.09,.09),random.uniform(-.09,.09),0) for _ in range(3)];me=bpy.data.meshes.new('s');me.from_pydata(v,[],[(0,1,2)]);o=link('s',me,paper);o.location=(random.uniform(-1.3,-.7),random.uniform(-.7,.3),.03+i*.002)
    torus(.25,-.25,.06,.2,.022,brass).rotation_euler=(0,0,0);cyl(.25,-.25,.06,.19,.008,mat('lg',(1,1,1),rough=(0,0),bump=0,glass=True,ior=1.5));box(.46,-.5,.06,.08,.34,.05,black,.02,rz=.72)
    cyl(-1.35,.65,.5,.04,1.0,brass);cyl(-1.2,.6,1.0,.28,.24,dark,r2=.1);light('SPOT',(-1.15,.55,.95),120,(1,.68,.34),1.5,(.1,-.05,0),115,.7);light('AREA',(2,-1,1.5),12,(.35,.5,1),.8,(0,0,0))
    haze((0,0,.8),(5,4,1.7),.05,(1,.85,.65));sky((.003,.003,.004),(.003,.003,.004),(.003,.003,.004));camera((.25,-1.75,1.5),(-.05,0,0),37,1.8)
def s_sandwich():
    box(0,0,-.1,6,4,.2,wood,.02);box(0,0,.008,1.7,1.2,.01,paper,rz=.12)
    crust=mat('crust',(.28,.11,.02),(.62,.32,.08),3,(.45,.75),.8,sss=.3);crumb=mat('crumb',(.72,.52,.24),(.90,.74,.44),9,(.7,.95),1,sss=.5)
    salami=mat('salami',(.22,.012,.010),(.42,.05,.03),9,(.25,.5),.4,sss=.4);fat=mat('fat',(.75,.55,.45),rough=(.3,.5),bump=.1,sss=.6);lettuce=mat('lettuce',(.07,.20,.015),(.22,.42,.05),4,(.35,.6),.6,sss=.5)
    def loaf(z,h,m,sx=.62,sy=.3):
        o=blob(0,0,z,1,m,.05,2.2,(sx,sy,h),6)
        for p in o.data.vertices:
            # bite taken out of the right-hand end
            for bx,by,r in((.62,.12,.17),(.66,-.06,.15),(.55,.27,.13)):
                d=math.hypot(p.co.x-bx,p.co.y-by)
                if d<r:k=r/max(d,1e-5);p.co.x=bx+(p.co.x-bx)*k;p.co.y=by+(p.co.y-by)*k
        return o
    loaf(.09,.075,crumb);loaf(.07,.06,crust,.63,.31)
    o=loaf(.165,.022,lettuce,.65,.34)
    for p in o.data.vertices:p.co.z+=noise.noise(p.co*14)*.03
    for i in range(7):
        x=-.45+i*.14;y=random.uniform(-.09,.07);cyl(x,y,.195+i%2*.012,.17,.018,salami).rotation_euler=(random.uniform(-.12,.12),random.uniform(-.18,.18),0)
        for _ in range(9):cyl(x+random.uniform(-.11,.11),y+random.uniform(-.11,.11),.21+i%2*.012,random.uniform(.007,.018),.006,fat)
    loaf(.28,.095,crust,.61,.3)
    for _ in range(260):blob(random.gauss(.55,.28),random.gauss(-.22,.2),.022,random.uniform(.004,.014),crumb,.3,2,sub=2,smooth=False)
    light('SUN',(0,0,3),3.5,(1,.52,.2),to=(-2,-1.2,2));light('AREA',(-1.4,-1,1.2),22,(1,.8,.55),.6,(0,0,.2));light('AREA',(1,1.5,.8),35,(.4,.55,1),.5,(0,0,.2))
    haze((0,.5,.8),(5,3.5,1.6),.04,(1,.8,.55));sky((.02,.01,.006),(.015,.008,.005),(.004,.003,.003));camera((.55,-1.65,.85),(.02,0,.17),58,1.4)
def s_diamond():
    box(0,0,-.1,6,6,.2,mat('velvet',(.004,.004,.008),(.012,.012,.022),30,(.75,.95),.6));diamond(0,0,.47,.55,.3)
    for c,l in(((1,.72,.35),(-1.6,-.8,1.5)),((.35,.6,1),(1.7,.4,1.2)),((1,1,1),(.2,1.6,2.0)),((1,.35,.4),(-1.4,1.3,.4))):light('AREA',l,28,c,.25,(0,0,.4))
    light('SPOT',(0,-.3,2.6),90,(1,.95,.88),.3,(0,0,0),34)
    haze((0,0,1.2),(5,5,2.6),.05);sky((0,0,0),(.08,.09,.12),(.5,.55,.7),.5);camera((.5,-2.5,1.25),(0,0,.4),70,2.0)

globals()['s_'+NAME]()
sc.render.engine='CYCLES';c=sc.cycles;c.device='CPU';c.samples=SPP;c.use_adaptive_sampling=True;c.adaptive_threshold=.025;c.use_denoising=True
c.max_bounces=8 if NAME in('diamond','loot') else 5;c.diffuse_bounces=3;c.volume_bounces=0;c.sample_clamp_indirect=8
sc.render.resolution_x=W;sc.render.resolution_y=W*9//16;sc.render.filepath=OUT
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.2
bpy.ops.render.render(write_still=True)
