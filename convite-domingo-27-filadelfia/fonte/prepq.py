import sys; sys.path.insert(0,'/tmp/claude-0/s/022344465490/scratchpad/eng')
import prep
D=lambda x:dict(dev=x)
for s in (dict(id='q1',clip='8806',t=2.9,d=4.6,g=D(-.2)),dict(id='q3',clip='8803',t=.0,d=3.1,h=0,g=D(-.15)),dict(id='q4',clip='8796',t=.3,d=3.0,g=D(-.2)),dict(id='q5',clip='8797',t=1.6,d=3.2,g=D(-.2))): print(s['id'],prep.prep(s),flush=True)
