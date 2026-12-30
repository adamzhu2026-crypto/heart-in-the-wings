"""Verify the native SUITE timeline. Blender 4.5.18 LTS, no add-ons."""
import bpy, os, sys, json, math, hashlib, csv, struct
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
root=Path(bpy.data.filepath).resolve().parents[1]
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
alter=argv[0] if len(argv)==1 and argv[0].startswith('test-') else ''
def ok(b,m):
    if not b:raise RuntimeError(m)
    print('PASS',m,flush=True)
if alter=='test-mobile':bpy.data.objects['Mobile / 0'].animation_data_clear()
if alter=='test-card':bpy.data.objects['PROP_Heart'].animation_data_clear()
if alter=='test-fall':bpy.data.objects['VEGA . hips'].location.z+=.10
if alter=='test-cut':s.timeline_markers.remove(s.timeline_markers[1])
if alter=='test-format':s.render.image_settings.color_depth='8'
if alter=='test-short':s.frame_end=472
if alter=='test-hand':bpy.data.objects['JUNE . grip.L'].location.z+=.064
if alter=='test-glove':
    for o in s.objects:
        if o.name.startswith('Glove | palm') and o.parent.name=='VEGA | glove.R':
            o.location.z+=.027
if alter=='test-wrist':
    ob=bpy.data.objects['VEGA . grip.R']
    ob.rotation_euler.z+=1.2
if alter=='test-step':bpy.data.objects['VEGA . calf.R'].location.y+=.086
ok(s.name.startswith('SUITE') and bpy.app.version[:2]==(4,5) and s.frame_start==1 and s.frame_end==480 and s.render.fps==24 and s.render.fps_base==1 and s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1,'01 timeline and units')
im=s.render.image_settings
print('SETTINGS',im.file_format,im.color_depth,im.color_mode,s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.engine,s.eevee.taa_render_samples,s.view_settings.view_transform,s.render.filepath,flush=True)
ok(im.file_format=='PNG' and im.color_depth=='16' and im.color_mode=='RGB' and (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1280,720,100) and s.render.engine=='BLENDER_EEVEE_NEXT' and s.eevee.taa_render_samples==32 and s.view_settings.view_transform=='Standard' and s.render.filepath.replace(chr(92),"/")=='//../04_render/SH01/####','02 RGB16 and EEVEE settings')
ok(not bpy.data.libraries and not list(bpy.utils.blend_paths(absolute=False,packed=False)) and not any(a.animation_data and len(a.animation_data.drivers) for a in s.objects) and not any(z.type in {'CLOTH','SOFT_BODY','FLUID','NODES','DYNAMIC_PAINT'} for o in s.objects for z in o.modifiers) and not s.rigidbody_world,'03 self contained and keyed')
shots=list(csv.DictReader((root/'shotlist.csv').open(encoding='utf8')))
markers=sorted(s.timeline_markers,key=lambda m:m.frame)
ok(len(shots)==len(markers)==8 and len(bpy.data.cameras)==8 and all(m.frame==i*60+1 and m.camera and m.camera.name==r['camera'] and m.name.startswith(r['shot']) and int(r['frame_in'])==m.frame and int(r['frame_out'])==m.frame+59 and m.camera.animation_data for i,(m,r) in enumerate(zip(markers,shots))),'04 bound cameras vs shotlist')
def byname(n):return s.objects[n]

import numpy as np

tags=['VEGA','JUNE']
arms=[byname('RIG_'+t)for t in tags]
def loc(n):return byname(n).matrix_world.translation.copy()
def xyz(t,k):return loc(t+' . '+k)
def margin(p):
    q=world_to_camera_view(s,s.camera,p)
    return min(q.x,q.y,1-q.x,1-q.y) if q.z>0 else -1
ok(len(bpy.data.armatures)==2 and all(len(o.pose.bones)==15 and sum(1 for b in o.pose.bones if b.parent)==14 and o.animation_data and sum(1 for q in s.objects if q.parent==o and q.parent_type=='BONE' and q.children)==15 for o in arms),'05 two independent animated 15-bone performers')
card=byname('PROP_Heart')
legs=[];play=[];views=[];join=[];cams=[];centres=[];dials=[[],[],[]];glint=[];tips=[];releases=[]
data={};bounds=[];hinges=[];mobs=[byname('Mobile / '+str(i))for i in range(3)]
palms={}
for tag in tags:
    for k in ('.L','.R'):
        obj=byname(tag+' | glove'+k)
        skin=next(o for o in obj.children if o.name.startswith('Glove | palm'))
        palms[(tag,k)]=skin
def bearing(tag,k,sn):
    palm=palms[(tag,k)]
    # Vertex at x=57 mm on the loaded palm, positive or negative side.
    point=palm.data.vertices[75*64+(48 if sn>0 else 16)]
    return palm.matrix_world@point.co
bearing_gaps=[];bearing_deltas=[];support=[];edge=[];clipping=[];rot={};spin=[]
for f in range(1,481):
    s.frame_set(f);j=(f-1)//60
    cams.append(s.camera.name==shots[j]['camera'])
    ca=card.matrix_world.translation.copy()
    data[f]=[xyz(t,'hips')for t in tags]+[xyz('VEGA','shoe.R'),ca]+[xyz(t,'head')for t in tags]
    if 160<=f<=281:play.append((ca-xyz('VEGA','shoe.R')-Vector((.044,-.006,-.104))).length)
    corners=[card.matrix_world@Vector((x,y,z)) for x in (-.162,.162) for y in (-.23328,.23328) for z in (-.004,.003)]
    clipping.append((min(q.z for q in corners),f))
    if j!=4:edge.append((min(margin(q) for q in corners),f))
    if f<=65 or f>=412:
        a0=card.matrix_world@Vector((0,-.23328,0))
        support.append(((a0-bearing('VEGA','.R',1)).length,f))
    for tag in tags:
        for k in ('.L','.R'):
            name=tag+' . grip'+k
            q=byname(name).matrix_world.to_quaternion()
            if name in rot:
                a=math.degrees(2*math.acos(min(1.,abs(rot[name].dot(q)))))
                spin.append((a,f,name))
            rot[name]=q.copy()
    if f in (64,124,326,410):
        glint.append(sum(o.scale.x>.65 for o in s.objects if o.name.startswith('Magic glint')))
    if 65<=f<=180 or 387<=f<=416:tips.append((margin(ca),f))
    for tag in tags:
        hinges.append((xyz(tag,'hips')-xyz(tag,'spine')).length)
        for k in ('.L','.R'):
            for p0,p1,ref in [('thigh','calf',.389),('calf','shoe',.395),('upper_arm','forearm',.317),('forearm','grip',.342)]:
                join.append(abs((xyz(tag,p0+k)-xyz(tag,p1+k)).length-ref))
            legs.append(xyz(tag,'shoe'+k).z)
            if 193<=f<=361:views.append((margin(xyz(tag,'grip'+k)),f,tag+k))
    for side,k1,k2,lo,hi in [(1,'.R','.L',193,384),(-1,'.L','.R',207,361)]:
        a=xyz('VEGA','grip'+k1)
        b=xyz('JUNE','grip'+k2)
        if lo<=f<=hi:
            pa=a+Vector((.057,0,-.035*side))
            pb=b+Vector((-.057,0,.035*side))
            centres.append((pa-pb).length)
            sa=bearing('VEGA',k1,side)
            sb=bearing('JUNE',k2,-side)
            bearing_gaps.append((sa-sb).length)
            bearing_deltas.append(max((sa-pa).length,(sb-pb).length))
        elif f<=115 or f>=425:releases.append((a-b).length)
    if j!=2:
        for tag in tags:
            if j!=1:bounds.append((margin(xyz(tag,'head')),f,tag))
    for k,m in enumerate(mobs):dials[k].append(m.rotation_euler.y)
dx=data[218][2].x-data[166][2].x
dz=data[163][0].z-min(data[f][0].z for f in range(190,240))
print('CONTACT',len(centres),'max gap mm',max(centres)*1000,'released min',min(releases),flush=True)
print('JOINTS',len(join),max(join),min(legs),max(legs),'feet variance',max(play),'slip dx / drop dz',dx,dz,'hip hinge',max(hinges),flush=True)
print('MOTION',[max(t)-min(t)for t in dials],glint,len(s.objects),len(bpy.data.actions),flush=True)
print('FRAME',len(cams),min(views),min(tips),min(bounds),flush=True)
ok(max(join)<.0002 and min(legs)>.099 and max(legs)>.190,'06 joints and shoe anchors, 480 frames')
ok(len(centres)==347 and max(centres)<.0001 and min(releases)>.24,'07 pair of palm anchors f193-384 and second f207-361, then separate')
ok(card.animation_data and len(play)==122 and max(play)<.0001 and .416<dx<.418 and data[65][3].z>1 and data[400][3].z>.37 and data[320][3].z<.006,'08 same playing card carries the sliding shoe then lifts')
ok(len(hinges)==960 and max(hinges)<.0001 and dz>.203 and max(data[219][0].z,data[219][1].z)<.65 and .79<data[370][0].z<.885 and .79<data[370][1].z<.885 and all(data[456][k].z<min(data[430][k].z,data[480][k].z)for k in (4,5)),'09 fall, counterweight, recovery and final bow')
ok(all(max(a)-min(a)>1.25 for a in dials) and glint==[12,0,0,12],'10 three suspended orbits and the two bursts')
ok(all(cams) and min(views)[0]>.035 and min(tips)[0]>.022 and min(bounds)[0]>.012,'11 bound cameras, grips, heads and sliding card in frame')
print('GRIP',len(bearing_gaps),'pairs max surface point gap mm',max(bearing_gaps)*1000,'vs anchor mm',max(bearing_deltas)*1000)
print('SUPPORT',len(support),'presentations worst m / frame',max(support),'min deck',min(clipping),'corner margin',min(edge))
print('ACTING',len(spin),'consecutive steps max wrist degrees',max(spin))
ok(len(bearing_gaps)==347 and max(bearing_gaps)<.0001 and max(bearing_deltas)<.0001,'12 opposing glove mesh vertices under load')
ok(len(support)==134 and max(support)[0]<.0001 and min(clipping)[0]>-.00011 and min(edge)[0]>.017,'13 card root on glove, above deck and in frame during flight')
ok(len(spin)==1916 and max(spin)[0]<22.,'14 continuous wrist rotation across all frame pairs')
skinned=[o for o in s.objects if o.type=='MESH' and any(m.type=='ARMATURE' and m.object in arms for m in o.modifiers)]
faces=[o for o in s.objects if o.name.startswith('Anatomy | face') and o.data.shape_keys]
lids=[o for o in s.objects if o.name.startswith('Upper lid') and o.type=='MESH' and o.data.shape_keys]
print('ACTING','weighted parts',len(skinned),'portraits',len(faces),'upper lids',len(lids))
ok(len(skinned)>=8 and len(faces)==2 and len(lids)==4 and all(o.data.shape_keys.animation_data for o in faces+lids),'15 skinned tailoring and editable expressions')
if argv==['images']:
    images=sorted((root/'04_render').glob('SH*/*.png'))
    ok(len(images)==480 and all(p.relative_to(root).as_posix()=='04_render/SH%02d/%04d.png'%((i-1)//60+1,i) and p.open('rb').read(26)==b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'+struct.pack('>IIBB',1280,720,16,2)for i,p in enumerate(images,1)),'16 480 numbered RGB16 PNG frames')
s.frame_set(1)
print('VERIFIED SUITE')
