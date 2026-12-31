from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from terrace_rain import update, DRIP, DROP_LIGHT
update('EaveDrops',DRIP,DROP_LIGHT)
