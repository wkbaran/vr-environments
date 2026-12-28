"""Generate a reproducible, fictional all-sky catalog for the public edition."""
import math, csv
from pathlib import Path
import numpy as np
n=119500
random=np.random.default_rng(665908)
ra=random.uniform(0,24,n)
dec=np.degrees(np.arcsin(random.uniform(-1,1,n)))
# A broad tilted belt gives the distribution a denser plane.
lane=random.random(n)<.21
dec[lane]=np.clip(44*np.sin(ra[lane]*np.pi/12+2.9)+random.normal(0,13,int(lane.sum())),-87,87)
bv=np.clip(random.normal(.48,.43,n),-.32,1.78)
mag=np.maximum(-1.2,9.45+np.log10(np.maximum(random.random(n),1e-7))/.451)
target=Path(__file__).resolve().parents[1]/'Saved/Field.csv'
target.parent.mkdir(exist_ok=True)
with target.open('w',newline='') as f:
    rows=csv.writer(f)
    rows.writerow(['RA','DEC','Magnitude','ColorIndex'])
    rows.writerows(zip(ra,dec,mag,bv))
