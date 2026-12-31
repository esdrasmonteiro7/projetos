import json
W=[w for w in json.load(open('words_turbo.json'))]
E=json.load(open('../stage/a/edl.json')); T0=6.0
def M(x):
    for s in E['segs']:
        if x<s['a']: return s['t']+T0
        if x<=s['b']: return s['t']+x-s['a']+T0
    return E['dur']+T0
# marcadores: * amarelo, # ciano, ! vermelho, - descarta palavra, +N junta N palavras, ~ espaço interno
C='''+2Um *altíssimo índice
de *popularidade,
e depois, enfim,
eu tive a oportunidade
de ser *vereador com ele.
E depois +2a~gente~sondou
a prefeita #Valcileia,
+2a~qual nós *apoiamos,
e ela se *elegeu,
e ela teve essa oportunidade,
me *convidou,
eu *aceitei esse desafio
de ser *secretário *de *governo,
onde eu tenho *muita *experiência
como secretário também.
Eu tive um *currículo que,
graças a Deus,
- não conto por vaidade,
mas *poucas *pessoas têm.
Fui secretário de *saúde,
fui de *transporte,
fui de abastecimento de *água,
fui secretário de *governo,
fui +2*vice-prefeito,
fui *presidente de câmara,
fui *vereador,
fui presidente de *comissões *de *finanças,
fui presidente de *várias *comissões na câmara.
Então, através
da minha *experiência,
a prefeita me *convidou
e eu *estou *lá,
aceitei esse desafio
de ser *secretário *de *governo
de uma administração
que precisa dar uma *continuidade,
- - …muito *alto
de uma *popularidade
do prefeito #Beto.
- -'''
i=0;out=[]
for ln in C.split('\n'):
    ws=[]; end=0
    for tk in ln.split(' '):
        if tk=='-': end=W[i]['e']; i+=1; continue
        n=1
        if tk[0]=='+': n=int(tk[1]); tk=tk[2:]
        src=W[i]['w']; s=W[i]['s']; end=W[i+n-1]['e']; i+=n
        c=''
        for ch,k in(('*','y'),('#','c'),('!','r')):
            if ch in tk: c=k; tk=tk.replace(ch,'')
        ws.append(dict(w=tk.replace('~','\u00a0'),t=round(M(s),3),c=c,src=src.strip()))
    if ws: out.append(dict(a=ws[0]['t'],b=round(M(end),3),ws=ws))
assert i==len(W),(i,len(W))
for a,b in zip(out,out[1:]): a['b']=round(min(b['a']-.0,max(a['b']+.12,b['a'] if b['a']-a['b']<.45 else a['b']+.3)),3)
json.dump(out,open('../stage/a/caps.json','w'),ensure_ascii=False)
for p in out: print(p['a'],p['b'],' '.join(w['w'] for w in p['ws']))
