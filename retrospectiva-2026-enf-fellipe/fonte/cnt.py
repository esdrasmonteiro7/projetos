import os,json; B='web/f'; d={i:len(os.listdir(f'{B}/{i}')) for i in os.listdir(B) if os.path.isdir(f'{B}/{i}') and os.path.exists(f'{B}/{i}.ok')}; d.update(json.load(open('web/small.json'))); CAP=dict(d_flam=120,d_and=148,d_bai=94,d_rua=132,d_abr=134,trib=272,trib2=157,w_tur=340); d.update({k:min(v,d.get(k,v)) for k,v in CAP.items()})
json.dump(d,open('web/counts.json','w')); print(len(d),d)
