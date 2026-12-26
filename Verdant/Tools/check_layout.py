"""Floor reachability and geometry regression test. Run from plain Python."""
import layout as room
from collections import deque
from math import atan2, degrees, isclose
assert all(isclose(a,b*2.54) for a,b in zip(room.bed[3:],(24,76,19.5)))
assert isclose(room.table[-1],room.bed[-1]-5.08)
grid={(x,y) for x in range(-445,1) for y in range(-285,206) if room.valid(x,y)}
exits=[s[-2:] for s in room.seats]
assert all(i in grid for i in exits)
q=deque([exits[0]])
visited=set(q)
while q:
 x,y=q.popleft()
 for p in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
  if p in grid and p not in visited:
   q.append(p)
   visited.add(p)
assert all(i in visited for i in exits),exits
assert grid==visited,len(grid-visited)
for i,s in enumerate(room.seats):
 x,y,z,pitch,yaw,*_=s
 assert any(a<=x<=c and b<=y<=d and h<z for a,b,c,d,h in map(room.zone,room.solids[:3]))
 print('Seat',i,'corner, main tower, right terrace (deg relative to gaze)',[round(degrees(atan2(Y-y,X-x))-yaw,2) for X,Y in [(0,205),(31800,1500),(2800,5500)]])
for xy in [(0,0),(-11,112),(-134,3),(-222,-57),(-258,-143),(-97,-166),(-447,9),(-236,156)]:assert xy not in grid,xy
print(len(visited),'reachable square centimetres including all four exits')
