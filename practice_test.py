from desktop import *
e=Engine()
e.start()
p=hidden([str(PS),'-NoProfile','-WindowStyle','Hidden','-File',str(ROOT/'sandbox.ps1')])
time.sleep(1.6)
targets={h:v for h,v in windows().items() if v[0]==p.pid and v[2]=='SkySaver practice'}
print(targets)
import desktop
def debug(e,p):
 a=decide(e,p)
 print(p['controls'][:5],a)
 return a
desktop.decide=debug
def accept(a,b):
 print('Practice review',repr(b))
 return a=='SkySaver practice' and (b.startswith('type Edit ') and b.endswith(' Juniper') or b=='click Button Preview')
d=Driver(e,targets,print,accept,limit=6)
d.engine.start()

time.sleep(.2)

try:
 print(direct(d,'Enter Juniper in Project name and click Preview. Report the resulting preview message.'))
 rows=native_rows(d.h)
 print(compact(rows))
 assert rows[1]['name']=='Juniper' and rows[-1]['name']=='Preview ready for Juniper'
 assert len(d.trace)==2
 print('PASS')
finally:
 print(d.trace)
 d.engine.stop()
 if p.poll() is None:p.terminate()
