# Starter for a new fight: one exchange with a visible build-up, living hovers and no hard cut. Copy it, rename it, change it.
# It is an example of the owner's notes, not an approved scene.
# All points in Studio axes (X, Y up, Z). F = Frieren, B = femme. Times are seconds.
SET='test arena.blend'                                    # your set in the folder Set, .blend or .glb
LIVE=1                                                    # limbs keep balancing in the air
# ---- paths: (0,0,start), then (start time, end time, target, curve, bow). Curves: launch, fall, ram, even, soft
FLOOR=1.2;UP=FLOOR+2.7                                     # floor height, body height of femme when standing
FWAY=[(0,0,(48,40,-70)),(.9,2.7,(46,43,-70),'soft'),      # rises a little while she gathers
 (2.95,3.25,(66.4,41.6,-71),'ram',(0,3,0)),               # the blow
 (3.27,3.9,(60,45,-74),'launch'),(4.3,5.6,(76,30,-92),'soft',(0,4,0)),(5.75,6.3,(80,38,-96),'launch',(0,2,0)),(6.4,8.2,(80,39,-97),'soft')]
BWAY=[(0,0,(72,42,-72)),(.5,1.7,(73,41,-73),'soft'),(1.8,2.9,(71,41,-71.5),'soft'),
 (3.27,3.85,(92,UP,-108),'fall',(0,3,0)),(3.85,4.7,(98,UP,-134),'launch'),(5.7,6.15,(104,36,-118),'launch',(6,0,0)),(6.3,8.2,(104,38,-116),'soft')]
# ---- poses: (time, pose, how fast it blends in)
FACT=[(0,'hover'),(.85,'wind',.12),(1.35,'charge',.16),(2.72,'wind',.05),(3.1,'swing',.03),(3.45,'hover',.09),(4.35,'fly',.12),(5.3,'hover',.1),(5.75,'fly',.05),(6.15,'hover',.1)]
BACT=[(0,'hover'),(2.6,'brace',.1),(3.27,'flung',.03),(3.85,'skid',.03),(4.6,'kneel',.07),(5.45,'crouch',.07),(5.7,'fly',.04),(6.05,'hover',.1)]
GROUND=dict(B=[(3.85,5.7,FLOOR)])                         # who stands on the ground: from, to, floor height
# ---- still pictures at a hit (time, pictures), camera jolt (time, strength), lens opening at a launch (time, degrees), tumble (from, to, who, degrees)
HOLD=[(3.25,8),(3.85,5)]
HIT=[(3.25,1),(3.85,.8)]
KICK=[(2.95,8),(5.7,8)]
FLIP=[(3.27,3.85,'B',360)]
END=8.2
LABEL=[(.85,'Build-up'),(2.72,'Release'),(3.25,'HIT'),(3.85,'femme lands'),(5.7,'Answer')]
# ---- camera, upright 9:16. mix 0 = femme, 1 = Frieren. yaw 0 looks along -Z, 90 along +X
VIEW=[(0,sh(mix=.5,yaw=20,pitch=14,share=.13,lens=58,tilt=0)),
 (.8,sh(mix=1,yaw=48,pitch=24,share=.11,lens=72,tilt=5,time=.17,aim=.35,both=False)),        # build-up: quick pull-out
 (1.3,sh(mix=1,yaw=74,pitch=17,share=.33,lens=44,tilt=5,time=.45,aim=.08,both=False,follow=.03,lag=2)),   # slow push in, 16 degrees beside the line to femme
 (2.92,sh(mix=1,yaw=36,pitch=22,share=.11,lens=74,tilt=-6,time=.09,aim=.4,both=False,follow=.03,lag=3)),   # release: quick and wide, first only for her
 (3.2,sh(mix=.5,yaw=30,pitch=22,share=.11,lens=74,tilt=-6,time=.13,aim=.5)),                 # from here both must fit
 (3.27,sh(mix=.1,yaw=26,pitch=26,share=.10,lens=66,tilt=-4,time=.3,aim=.3,lag=24)),
 (4.4,sh(mix=.2,yaw=10,pitch=20,share=.12,lens=60,tilt=3,time=.6,aim=.4)),
 (5.65,sh(mix=.3,yaw=-6,pitch=18,share=.11,lens=62,tilt=5,time=.3,aim=.5)),
 (6.6,sh(mix=.5,yaw=-14,pitch=14,share=.14,lens=58,tilt=0,time=.7,aim=.5))]
