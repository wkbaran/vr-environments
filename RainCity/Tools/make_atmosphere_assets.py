"""Original effect geometry and seamless procedural audio. Run with Blender -b -P."""
import bpy, math, random, wave, json
import numpy as np
from pathlib import Path

OUT = Path(__file__).parent / 'atmosphere_sources'
OUT.mkdir(exist_ok=True)
rng = random.Random(814)

def export_mesh(name, verts, faces, colors, slots, face_slots):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    mesh = bpy.data.meshes.new(name)
    # Input centimetres; FBX exports metres with unit conversion.
    mesh.from_pydata([(x/100,y/100,z/100) for x,y,z in verts], [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    for slot in slots:
        mesh.materials.append(bpy.data.materials.new(slot))
    for poly, slot in zip(mesh.polygons, face_slots): poly.material_index = slot
    uv=mesh.uv_layers.new(name='UVMap')
    for poly in mesh.polygons:
        for loop_index, coord in zip(poly.loop_indices,[(0,0),(1,0),(1,1),(0,1)]):
            uv.data[loop_index].uv=coord
    attr = mesh.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='CORNER')
    for loop in mesh.loops: attr.data[loop.index].color = colors[loop.vertex_index]
    bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')), use_selection=True,
        object_types={'MESH'}, add_leaf_bones=False, axis_forward='-Y', axis_up='Z',
        apply_unit_scale=True, bake_anim=False, colors_type='LINEAR',mesh_smooth_type='FACE')

verts,faces,colors = [],[],[]
# Two crossed narrow ribbons per droplet. No translucent layers or particle simulation.
for i in range(1800):
    x = rng.uniform(480,2600) if i<1100 else rng.uniform(2600,11000)
    y = rng.uniform(-2100,2100) if i<1100 else rng.uniform(-6000,6000)
    length = rng.uniform(14,33) if i<1100 else rng.uniform(28,60)
    width = rng.uniform(.35,.7) if i<1100 else rng.uniform(1,1.8)
    phase, brightness = rng.random(),rng.uniform(.35,1)
    for dx,dy in [(width,0),(0,width)]:
        base=len(verts)
        verts += [(x-dx,y-dy,-length/2),(x+dx,y+dy,-length/2),
                  (x+dx-3,y+dy,length/2),(x-dx-3,y-dy,length/2)]
        colors += [(phase,brightness,0,1)]*4
        faces += [(base,base+1,base+2,base+3)]
export_mesh('SM_RainVolume',verts,faces,colors,['Rain'],[0]*len(faces))

verts,faces,colors,face_slots=[],[],[],[]
def box(center,size,color,slot):
    base=len(verts)
    x,y,z=center; sx,sy,sz=[v/2 for v in size]
    verts.extend([(x+dx*sx,y+dy*sy,z+dz*sz) for dx,dy,dz in
                  [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]])
    colors.extend([color]*8)
    for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
        faces.append(tuple(base+j for j in f));face_slots.append(slot)
for bridge,x in enumerate([3600,8200,14500]):
    for direction in [0,1]:
        for car in range(3):
            phase=(car/3+rng.uniform(0,.12))%1
            color=(phase,direction,.3+bridge*.25,1)
            xx=x+(-58 if direction==0 else 58)
            box((xx,0,-611),(78,156,46),color,0)
            box((xx,0,-579),(65,82,23),color,1)
            front=1 if direction==0 else -1
            for lightx in [-24,24]:
                box((xx+lightx,front*80,-605),(16,4,12),color,2)
                box((xx+lightx,-front*80,-605),(13,4,10),color,3)
export_mesh('SM_BridgeTraffic',verts,faces,colors,['Body','Windows','Headlights','Taillights'],face_slots)

sr=48000
def noise_loop(seconds,low,high,seed):
    n=int(sr*seconds); r=np.random.default_rng(seed)
    freq=np.fft.rfftfreq(n,1/sr)
    spec=np.fft.rfft(r.standard_normal(n))
    filt=(1-np.exp(-(freq/max(low,1))**2))*np.exp(-(freq/high)**2)
    signal=np.fft.irfft(spec*filt,n)
    return signal/max(np.std(signal),1e-9)
def write_wav(name,signal):
    # Conservative levels, no clipping; matching endpoint slope from circular construction.
    signal=np.asarray(signal)
    peak=float(np.max(np.abs(signal)))
    if peak>.75: signal*=.75/peak
    channels=1 if signal.ndim==1 else signal.shape[1]
    with wave.open(str(OUT/(name+'.wav')),'wb') as f:
        f.setnchannels(channels);f.setsampwidth(2);f.setframerate(sr)
        f.writeframes((signal*32767).astype('<i2').tobytes())
    return {'seconds':len(signal)/sr,'peak':float(np.max(np.abs(signal))),
            'rms':float(np.sqrt(np.mean(signal**2))),'channels':channels}

seconds=47;n=sr*seconds;t=np.arange(n)/sr
rain=[]
for ch in range(2):
    s=noise_loop(seconds,300,8500,30+ch)*.085
    s*=.83+.12*np.sin(2*np.pi*t/seconds)+.05*np.sin(6*np.pi*t/seconds+ch*.3)
    rain.append(s)
roof=noise_loop(seconds,500,4200,49)*.035
r=np.random.default_rng(53)
for start in r.integers(0,n,650):
    length=int(sr*r.uniform(.008,.04));tt=np.arange(length)/sr
    tap=r.standard_normal(length)*np.exp(-tt/r.uniform(.002,.008))*r.uniform(.02,.08)
    roof[(start+np.arange(length))%n]+=tap
city_seconds=61;ct=np.arange(sr*city_seconds)/sr
city=noise_loop(city_seconds,45,650,66)*.018
city*=.8+.2*np.cos(2*np.pi*ct/city_seconds)
for center in [9,29,48]:
    delta=(ct-center+city_seconds/2)%city_seconds-city_seconds/2
    envelope=np.exp(-(delta/3.5)**2)
    city+=noise_loop(city_seconds,120,1300,center)*.012*envelope
report={'rain':write_wav('A_RainExterior',np.stack(rain,axis=1)),
        'roof':write_wav('A_RoofPatters',roof),'city':write_wav('A_DistantCity',city)}
(OUT/'source_report.json').write_text(json.dumps(report,indent=2))
print('ATMOSPHERE_SOURCES_COMPLETE',report)
