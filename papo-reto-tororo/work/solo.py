# áudio e espectro da vinheta avulsa (8,0 s)
import re
src=open('mix.py').read(); pre=src.split("# corpo\ndef M(x)")[0]
pre=pre.replace("(0,50.4,7.2),(78.6,85.2,52.2),(85.2,87.8,94.8)","(0,5.4,7.2),(5.4,8.0,94.8)").replace("add(5.2,riser(.65),-5); add(5.84,boom(44,.7),-7)","add(4.82,bell(),-14,-.3)").replace("for k in range(22): add(5.86+k*.02,click(),-14+rng.uniform(-3,2),rng.uniform(-.8,.8))","")
exec(pre)
mx=(normal*db(-8.0)+FX*db(-2))[:int(8*SR)]; L=int(.2*SR); mx[-L:]*=np.linspace(1,0,L)[:,None]; sf.write('solo_raw.wav',mx.astype('f4'),SR,subtype='FLOAT')
subprocess.run('ffmpeg -v error -y -i solo_raw.wav -af "alimiter=limit=0.80:attack=4:release=60:level=false" -ar 48000 solo.wav',shell=True,check=True)
exec("def spec"+src.split("def spec")[1].split("o=spec(")[0]); o=spec(normal.mean(1)*db(-8)*1.0,481); full=spec(bed([(0,50.4,7.2)],N).mean(1)*db(-8),341); lo=np.percentile(full[126:340],25,axis=0)
json.dump(norm(o,np.arange(126,340)),open('../stage/a/spec_solo.json','w'))
