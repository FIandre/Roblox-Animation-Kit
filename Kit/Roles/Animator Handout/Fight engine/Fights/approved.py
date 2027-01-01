# The approved fight, 14.8 s. Do not change this file: copy it for a new fight.
# It was made before the owner asked for visible build-ups and living hovers, so both are missing here. starter.py shows them.
# All points in Studio axes (X, Y up, Z). F = Frieren, B = femme. Times are story seconds, not film seconds.
SET='test arena.blend'
LIVE=0                                                   # approved without limb corrections; new fights use 1
FLOAT=dict(size=.32,above=60,begin=.6,stop=12.95)
# ---- paths: (0,0,start), then (start time, end time, target, curve, bow). Curves: launch, fall, ram, even, soft
A,B=(-37.767,128.927,-11.598),(-27.406,127.149,-12.57)
G1,G2=1.2+2.75,45.2+2.7                                  # body height when standing on the ground (1.2) and on the terrace (45.2)
FWAY=[(0,0,A),(.56,1.2,(-28,122,-88),'launch',(0,5,0)),(2.47,2.95,(-30,119,-98),'launch',(0,1,0)),(3.0,4.1,(-28,121,-90),'soft'),
 (4.30,4.92,(-38,G1,-152),'fall',(0,2,0)),(4.92,5.55,(-40,G1,-186),'launch'),
 (6.62,6.95,(-36.4,27.2,-154.2),'ram'),(6.98,7.5,(-37,40,-148),'launch'),(7.75,8.85,(-44,86,-84),'soft',(0,11,0)),
 (9.75,10.15,(-52,118,-70),'launch',(-3,0,0)),(10.2,10.6,(-62,137,-34),'launch',(0,3,-4)),(10.64,10.84,(-35.6,130,-13.4),'ram'),(10.86,11.5,(-49,131,-14),'launch',(0,2,0)),(11.55,12.7,A,'soft')]
BWAY=[(0,0,B),(.9,1.34,(-58,110,-36),'launch',(-6,0,6)),(1.34,1.8,(8,121,-46),'launch',(0,-5,-6)),(1.8,2.22,(-48,133,-60),'launch',(0,6,0)),
 (2.25,2.45,(-28.6,122.9,-84.2),'ram'),(2.47,3.0,(-20,128,-64),'launch',(0,4,0)),(3.05,3.65,(-20,129,-65),'soft'),
 (3.65,4.02,(-2,143,-82),'launch',(6,2,0)),(4.05,4.28,(-27.7,124.7,-87.6),'ram',(0,3,0)),(4.30,4.8,(-29,128,-84),'launch'),(4.85,5.75,(-36,30,-150),'soft',(0,8,6)),
 (6.98,7.62,(-46,G2,-45),'even',(0,40,0)),(7.62,8.5,(-49,G2,-17),'launch'),
 (9.3,9.72,(-13,86,-48),'launch',(6,0,8)),(9.72,10.12,(-64,116,-56),'launch',(0,3,8)),(10.12,10.56,(-4,140,-28),'launch',(0,5,-6)),(10.62,10.84,(-30.4,130,-13.2),'ram'),(10.86,11.5,(-14,132,-9),'launch',(0,3,0)),(11.55,12.7,B,'soft')]
# ---- poses: (time, pose, how fast it blends in)
FACT=[(0,'hover'),(.48,'fly'),(1.0,'cast'),(1.32,'hover'),(1.42,'cast'),(1.75,'wind'),(1.9,'cast'),(2.2,'brace'),(2.47,'flung'),(2.85,'hover'),(4.02,'brace'),(4.30,'flung'),(4.92,'skid',.03),(5.5,'kneel'),(6.05,'stand',.12),(6.32,'crouch',.06),(6.6,'wind',.03),(6.84,'swing',.03),(7.3,'hover'),(8.2,'hover'),(9.3,'cast'),(9.74,'fly'),(10.05,'cast'),(10.2,'fly'),(10.55,'wind',.03),(10.74,'swing',.03),(10.88,'flung'),(11.3,'hover',.12)]
BACT=[(0,'hover'),(.78,'dive'),(.9,'fly'),(2.24,'ram',.03),(2.47,'flung'),(2.8,'hover'),(3.5,'dive',.06),(3.65,'fly'),(4.05,'kick',.035),(4.4,'hover'),(4.85,'fly',.08),(5.4,'hover'),(6.72,'brace'),(6.98,'flung'),(7.62,'skid',.03),(8.45,'kneel'),(9.12,'crouch',.07),(9.3,'fly'),(10.6,'ram',.03),(10.88,'flung'),(11.3,'hover',.12)]
GROUND=dict(F=[(4.92,6.62,1.2)],B=[(7.62,9.3,45.2)])      # who stands on the ground: from, to, floor height
# ---- still pictures at a hit (time, pictures), camera jolt (time, strength), lens opening at a launch (time, degrees), tumble (from, to, who, degrees)
HOLD=[(2.45,6),(4.28,7),(4.92,5),(6.95,8),(7.62,7),(10.84,8)]
HIT=[(2.45,.8),(4.28,1),(4.92,.8),(6.95,1.1),(7.62,1),(10.84,1.1)]
KICK=[(.56,6),(.9,8),(1.34,6),(1.8,6),(3.65,8),(6.62,12),(9.3,10),(9.72,6),(10.12,6)]
FLIP=[(4.30,4.92,'F',360),(6.98,7.62,'B',360)]
# ---- length. MARK = story time to film picture. Here it was fitted to a beat; leave MARK out for normal speed
END=13.7
MARK=[(0,0),(2.45,78),(4.28,128),(4.92,152),(6.95,227),(7.62,252),(9.3,301),(9.72,320),(10.12,332),(10.84,351)]
# ---- camera. START = fixed first picture; 'back' = return to it (from, seconds). OPEN = its centre point for the upright picture
START=dict(pos=(-35,154,-3),aim=(-15,45,-23),lens=48.56111786043405,hold=.12,blend=.85,back=(11.35,1.35))
OPEN=(.392,.47);PULL=11
# upright 9:16, the finished format
VIEW=[(0,sh(yaw=20,pitch=52,share=.13)),(.9,sh(yaw=0,pitch=24,share=.10,lens=62,tilt=-5)),(1.75,sh(yaw=-26,pitch=20,share=.11,lens=62,tilt=5)),(2.18,sh(yaw=-52,pitch=15,share=.15,lens=60,tilt=4,time=.17,aim=.5)),(2.47,sh(yaw=-44,pitch=16,share=.14,lens=58,tilt=0,time=.45,aim=.5)),
 (3.6,sh(yaw=-40,pitch=20,share=.12,lens=62,tilt=5)),(3.98,sh(yaw=-56,pitch=16,share=.15,lens=62,tilt=5,time=.18,aim=.5)),(4.30,sh(mix=.75,yaw=-46,pitch=34,share=.10,lens=64,tilt=-4,time=.22,aim=.35,lag=26)),(5.1,sh(mix=.5,yaw=-40,pitch=24,share=.12,lens=62,tilt=0,aim=.5,time=.5)),(6.55,sh(mix=.3,yaw=-58,pitch=16,share=.14,lens=62,tilt=5,aim=.5,time=.2)),
 (6.98,sh(mix=1,yaw=-58,pitch=12,share=.15,lens=66,tilt=3,aim=.1,time=.3,both=False)),
 (7.21,sh(mix=0,yaw=8,pitch=-17,share=.13,lens=74,tilt=4,aim=0,cut=True,stand=(-54,49.6,-19),follow=.05)),
 (7.625,sh(yaw=6,pitch=27,share=.05,lens=64,tilt=-4,aim=.3,cut=True)),(7.95,sh(yaw=-6,pitch=20,share=.12,lens=60,tilt=0,aim=.4,time=1.0)),
 (9.3,sh(yaw=-2,pitch=23,share=.10,lens=62,tilt=5)),(10.12,sh(yaw=6,pitch=28,share=.11,lens=62,tilt=-5)),(10.58,sh(yaw=14,pitch=24,share=.15,lens=60,tilt=-4,time=.16,aim=.5)),(10.86,sh(yaw=24,pitch=46,share=.13,lens=58,tilt=0,time=.5))]
# wide 16:9, only for checking
VIEW_WIDE=[(0,sh(yaw=20,pitch=52,share=.13)),(.9,sh(yaw=0,pitch=24,share=.10,lens=62,tilt=-5)),(1.75,sh(yaw=-26,pitch=20,share=.11,lens=62,tilt=5)),(2.18,sh(yaw=-58,pitch=15,share=.17,lens=60,tilt=4,time=.17,aim=.5)),(2.47,sh(yaw=-52,pitch=14,share=.16,lens=58,tilt=0,time=.45,aim=.5)),
 (3.6,sh(yaw=-46,pitch=20,share=.12,lens=62,tilt=5)),(3.98,sh(yaw=-60,pitch=16,share=.16,lens=62,tilt=5,time=.18,aim=.5)),(4.30,sh(mix=.75,yaw=-52,pitch=34,share=.10,lens=64,tilt=-4,time=.22,aim=.35,lag=26)),(5.1,sh(mix=.5,yaw=-56,pitch=24,share=.13,lens=62,tilt=0,aim=.5,time=.5)),(6.55,sh(mix=.3,yaw=-64,pitch=16,share=.15,lens=62,tilt=5,aim=.5,time=.2)),
 (6.98,sh(mix=1,yaw=-58,pitch=12,share=.15,lens=66,tilt=3,aim=.1,time=.3,both=False)),
 (7.21,sh(mix=0,yaw=8,pitch=-17,share=.13,lens=74,tilt=4,aim=.12,cut=True,stand=(-54,49.6,-19),follow=.05)),
 (7.625,sh(yaw=6,pitch=27,share=.05,lens=64,tilt=-4,aim=.3,cut=True)),(7.95,sh(yaw=-6,pitch=20,share=.12,lens=60,tilt=0,aim=.4,time=1.0)),
 (9.3,sh(yaw=-2,pitch=23,share=.10,lens=62,tilt=5)),(10.12,sh(yaw=6,pitch=28,share=.11,lens=62,tilt=-5)),(10.58,sh(yaw=14,pitch=24,share=.16,lens=60,tilt=-4,time=.16,aim=.5)),(10.86,sh(yaw=24,pitch=46,share=.13,lens=58,tilt=0,time=.5))]
