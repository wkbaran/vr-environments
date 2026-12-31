"""Refresh just the local movable throw. The three instance materials live on the map."""
import runpy
from pathlib import Path
import unreal as u
imp=runpy.run_path(str(Path(__file__).with_name("import_storm.py")))
# UE can retain the previous convex bodies and append a new one on FBX reimport.
old=u.load_asset("/Game/Verdant/Meshes/SM_Pillow")
if old:
 body=old.get_editor_property("body_setup")
 body.set_editor_property("agg_geom",type(body.get_editor_property("agg_geom"))())
imp["reload"](["Pillow"])
mesh=u.load_asset("/Game/Verdant/Meshes/SM_Pillow")
bounds=mesh.get_bounds()
print("VERDANT THROW",bounds.origin,bounds.box_extent)
assert 19<bounds.box_extent.x<21 and 25<bounds.box_extent.y<27 and 9<bounds.box_extent.z<11
body=mesh.get_editor_property("body_setup")
geo=body.get_editor_property("agg_geom")
counts=[len(geo.get_editor_property(k+"_elems")) for k in ("box","convex","sphere","sphyl")]
print("VERDANT COLLISION",counts)
assert counts==[0,1,0,0]
