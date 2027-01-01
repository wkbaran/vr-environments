"""Refresh just the rear cabinet lighting on MeridianSignal.blend using the established bakes."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
dest=Path(args[0]) if args else root/'Art/Maps/T_Signal_A.png'
source=(root/'Tools/bake_signal.py').read_text(encoding='utf-8-sig')
bounce=(root/'Tools/bounce_dusk.py').read_text(encoding='utf-8-sig')
# Same placements as a complete bake. The back wall and all four shelf
# receivers are present, but only receivers of moved props are replaced.
exec(source[:source.index('atlas=np.ones')])
exec(bounce[bounce.index('imagepath='):bounce.index('atlas[:,:,1:3]=0')])
rgb=atlas
atlas=rgb[:,:,0]
code={}
exec(source[source.index('def bake('):source.index("bake('Stone','z'")])
def changed_shelves():
 for i in (0,1,3):
  bake('Timber','z',1,78.5+54*i,-444,-280,51,341,6+56*i,355,44,230,.23,.0018,.47)
changed_shelves()
atlas=rgb
exec(bounce[bounce.index('warm=['):bounce.index('exec(src[src.index')])
changed_shelves()
im.pixels.foreach_set(data)
im.filepath_raw=str(dest)
im.file_format='PNG'
im.save()
print('ATELIER rear wall contacts baked')
