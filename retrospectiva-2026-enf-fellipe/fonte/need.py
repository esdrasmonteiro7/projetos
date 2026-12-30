"""stop before rendering if any clip named in main.js has no frame count or no files"""
import json,re,os,sys
s=open('web/main.js').read(); N=json.load(open('web/counts.json')); ids=set(os.listdir('web/f'))|set(os.listdir('web/s')); ids={i for i in ids if not i.endswith('.ok')}
used={i for i in set(re.findall(r"\b\w+\b",s)) if i in ids}|set(re.search(r"Wd = '([^']+)'",s).group(1).split())|set(re.findall(r"'(\w+)'",re.search(r"mkWall\(w1in, 5, 5, \[([^\]]+)\]",s).group(1)))
bad=[i for i in sorted(used) if not N.get(i) or not (os.path.isdir(f'web/f/{i}') and len(os.listdir(f'web/f/{i}'))>=N[i] or os.path.isdir(f'web/s/{i}') and 2*len(os.listdir(f'web/s/{i}'))+1>=N[i])]
print('clipes usados',len(used),'com problema',bad); sys.exit(bool(bad))
