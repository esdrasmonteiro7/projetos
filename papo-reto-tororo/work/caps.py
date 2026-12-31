import json
W=[w for w in json.load(open('words_turbo.json'))]
E=json.load(open('../stage/a/edl.json')); T0=6.0
def M(x):
    for s in E['segs']:
        if x<s['a']: return s['t']+T0
        if x<=s['b']: return s['t']+x-s['a']+T0
    return E['dur']+T0
# marcadores: * amarelo, # ciano, ! vermelho, - descarta palavra, +N junta N palavras, ~ espaço interno
C='''É uma pergunta *interessante.
Eu tive uma #Secretaria #de #Saúde,
que todo mundo pode dizer:
essa foi a *mais *difícil e tal,
mas foi um *período *curto.
Mas uma secretaria que eu
tive *muita *dificuldade,
apesar do pouco tempo que eu tive,
foi o +2*IMTRANS,
por causa de uma *questão *cultural
do trânsito de #Manacapuru.
E eu que fui o *autor,
só pra você ter um exemplo,
o que é *política,
o que é *trânsito...
eu que fui o autor
do *maior *projeto de geração
de~*emprego *e *renda na nossa cidade,
que é o *mototáxi.
Muitas pessoas não conhecem.
Isso é um projeto de *minha *autoria.
Eu que trouxe +2pra #Manacapuru,
*não *existia mototáxi em Manacapuru.
Tinha uma !rejeição !extraordinária do taxista.
Colocamos esse *trabalho.
Hoje, - em #Manacapuru,
não tem uma pessoa
que eu possa dizer
que não~é *beneficiada
de um *mototáxi.
- - - trabalha de mototáxi, - tá ruim,
mas sai *de *manhã
e volta com *frango *de *noite
- - pra *jantar.
Mas o *trânsito,
por causa de umas !blitz,
esses próprios *mototaxistas,
e eu, +2então *prefeito,
foram !tacar !pedra na minha casa
por causa de !blitz.
Por causa de blitz, que era uma
*recomendação
do Ministério Público na época,
e por *determinação
do Ministério Público
existia blitz.
Mas eles não *entenderam,
foram na !minha !casa.
Todo mundo sabe essa história,
tá aí, é~só - - você *pesquisar.
- - - - - -
Tacaram !pedra na minha casa,
quebraram a !minha !casa,
quebraram o !carro,
derrubaram o meu !portão,
ameaçaram !de !morte.
Eu tive toda essa dificuldade como *prefeito,
de um #filho que eu criei.
Imagina como é que - é *educar.
Então, o *trânsito é muito difícil de se fazer,
então foi uma secretaria
que foi *muito *desafiadora
na minha vida.'''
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
