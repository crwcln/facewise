"""Dewey's face on the wall mirror, lit by the room, as see-through layers."""
import sys
from scene import *
from dewey import parts, layer, glints, MATS, OUT
import json
ppu,spp=int(sys.argv[1]),int(sys.argv[2]); K=2.2; ZC=2.18; W,H=1.56,2.16
for mode in ('am','pm'):
    build(mode); before=set(bpy.data.objects)
    P=parts(0,WALLY-.09-.078,ZC+.20,K,rim=.0175); P['gl']=glints(0,WALLY-.09-.058,ZC,W,H)
    for o in before: o.visible_camera=False
    ortho(0,ZC,1.7,2.3,ppu)
    layer(P,('glasses','blush','mouth','gl'),(),f'{OUT}/w-face_{mode}.png',spp)
    for e in ('open','shut','happy'): layer(P,(e,),('glasses',),f'{OUT}/w-{e}_{mode}.png',spp)
json.dump({'w':1.7,'h':2.3,'zc':ZC},open(f'{OUT}/wall.json','w'))
print('wall ok')
