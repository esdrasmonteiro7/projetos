# Guia de estilo: Mono Motion

Estilo de edição adotado como padrão a partir de 21/12/2026. Ele foi extraído quadro a quadro de um Reels de
referência (96,7 s, 720x1280, 30 fps, de @osantosslucas, sobre uma "skill de edição" para o Claude).
A réplica completa está em `projects/replica/`; todos os números abaixo saem dela e da análise do original.

> A tese do próprio vídeo também é a regra do estilo: **não ilustre uma palavra solta; anime o caminho da ideia.**
> Falou "dinheiro"? Não basta uma moeda girando: mostre quanto entrou, para onde foi e quanto sobrou.

---

## 1. Formato

| Item | Valor |
|---|---|
| Proporção | 9:16 vertical, entrega em 1080x1920 (projeto em coordenadas 720x1280, escala 1.5) |
| Quadros | 30 fps |
| Duração típica | 60–100 s, com um novo "beat" visual a cada **0,8–1,5 s** |
| Loudness | cerca de −14 LUFS integrado |
| Final | **em loop**: o último quadro desemboca no primeiro (Direct → estrela → lente + "Por que") |

## 2. Cor (monocromático absoluto)

Nenhum matiz, nunca. Só cinzas.

| Token | Valor | Uso |
|---|---|---|
| Fundo escuro | radial `#262626` (centro, ~44% da altura) → `#101010` → `#0a0a0a` (bordas) | padrão |
| Fundo claro | radial `#fbfbfb` → `#e6e6e6` → `#dedede` | blocos "didáticos" (legenda, moedas, pausa) |
| Tinta no escuro | `#f4f4f4` | texto principal |
| Tinta no claro | `#111111` | texto principal |
| Cinza secundário | `#8a8a8a`–`#9a9a9a` | palavra rebaixada ("100 mil" depois do "Lucrei"), riscos |
| Grão | ~26 pontinhos claros por quadro, sorteados e variando a cada quadro | dá textura de filme ao preto |

A alternância escuro ↔ claro marca **mudança de assunto**. No original: escuro (gancho) → claro ("E as suas?") →
escuro (prompt) → claro (legenda) → escuro ("a diferença tá no verbo") → claro (caminho do dinheiro) → escuro (sons) …

### Exceção: marcas de clientes
A logo de um cliente mantém as cores originais (ex.: o laranja `#F74B04` da VIEIRA). A cor da marca aparece
**só dentro da logo**; todo o resto (painéis, textos, check, brilhos) continua monocromático.
Quando o cliente pede emojis (ex.: 🤩 ✅), eles entram com as cores originais, e a cor da marca pode virar acento
(sublinhado, uma faísca a cada quatro). Versão "animada" para comemoração: impacto com tremida, onda de choque,
raios girando, faíscas, letras com quique e emojis com estica-e-puxa (ver `projects/vieira_concluida`).
Se o conteúdo tiver verde, o chroma key é **azul** (`--query bg=blue`).

## 3. Tipografia

- **Família**: grotesca de display, tipo SF Pro Display. No motor usamos **Inter Display** (incluída em `assets/fonts`).
- **Tracking**: −0,055em nos pesos 700–900; −0,04em nos pesos 400–600. Letras sempre "apertadas".
- **Hierarquia em dois níveis** (sempre centralizada, no máximo 3 linhas na tela):
  - linha de apoio: peso 500, 44–80 px (em 720 de largura);
  - palavra de impacto: peso 800–900, de **1,4x a 2,5x** a linha de apoio.
- **Cursiva** (Kaushan Script) e **mono** (JetBrains Mono) só quando a fonte *é* o assunto (seletor de fontes, prompt).

Tamanhos medidos (coordenadas 720x1280):

| Exemplo | Peso | Tamanho |
|---|---|---|
| "Por que" (gancho, sozinho) | 700 | 140 |
| "animações" / "Claude" | 800 | 112–140 |
| "suas?" (palavra-soco) | 900 | 196 |
| "30" / "3" (número herói) | 900 | 230–260 |
| "palavra", "100 mil", "Sobrou" | 800 | 110–156 |
| linhas de apoio ("com cara de", "Deixa mais") | 500 | 64–90 |
| rótulos pequenos ("Vendedor de curso", "Direct") | 500 | 32–48 |

## 4. Tipografia cinética: a assinatura

**Entrada letra a letra** (`revealChars` em `engine/components.js`):
cada caractere sobe de **0,55em abaixo**, sai de **desfoque 9px → 0**, cresce de **escala 0,55 → 1**, opacidade 0 → 1.
Duração 380 ms por letra, **atraso de 30–40 ms** entre letras, curva `outCubic`. As últimas letras ficam visivelmente
"mais baixas e menores" durante a entrada (efeito onda).

**Sincronia**: o texto entra **0,1–0,3 s antes** da palavra falada. Uma ideia por tela, nunca a frase inteira.

**Saídas** (sempre com desfoque, nunca corte seco de texto):
- *empurrar para cima*: sobe 70 px, desfoca até 14 px e some em 300 ms enquanto o próximo bloco entra por baixo;
- *zoom-out*: encolhe até 0,6–0,8 e desfoca;
- *mergulho*: a câmera entra num objeto e o texto voa para fora.

**Ênfase na palavra que muda o sentido** (nunca em todas):
peso/tamanho maior · caixa de seleção que varre da esquerda para a direita e inverte a cor · sublinhado desenhado à mão
com um brilho correndo · risco (strike) em cinza · troca de palavra no mesmo lugar ("Faturei" → "Lucrei") ·
rebaixar o resto para cinza e pequeno ("letra pequena").

## 5. Transições (catálogo)

| Tipo | Como é | Exemplos no original |
|---|---|---|
| **Match-cut por zoom** | câmera mergulha num objeto e o interior vira a próxima cena | lente → lente do iPhone; tela do iPhone → fundo branco; tela do Mac → textura CRT → barra de prompt; tecla Skill → cena escura |
| **Íris** | círculo cresce do centro com aro cinza | vírgula → claro; círculo escuro em "A diferença"; círculo branco em "Mudança importante" |
| **Cortina diagonal** | painel com borda inclinada atravessa a tela com brilho na borda | "01:00 de silêncio" → Mac |
| **Dissolve via cinza** | fundo passa por cinza-médio enquanto o objeto se move | moeda caindo (escuro → claro); "Sobrou" (claro → escuro) |
| **Morph de objeto** | uma forma vira a seguinte | pílula → cartão; onda → pausa → colchetes; reticências → moeda; moeda → caixa de som; moeda → relógio; selo do vinil → avatar; cards → timeline |
| **Desintegração** | objeto vira partículas que voam | Mac "edição feita por I.A" |

## 6. Movimento e câmera

- Nada fica parado mais de ~0,5 s: sempre há um leve drift, giro ou "respiração".
- Inclinações 3D sutis em blocos de texto e cartões (rotateX/rotateY ≤ 15°, rotate ≤ 5°).
- Curvas suaves (`outCubic`, `inOutCubic`, `smooth`); **overshoot (`outBack`) só para "pops"** (check, vírgula, moeda).
- Profundidade de campo: tudo que entra ou sai passa por desfoque.
- **Brilho (glint)**: estrela com risco horizontal percorrendo bordas de vidro e sublinhados; marca de "acabamento".

## 7. Objetos e interfaces

- **3D cromado/vidro escuro**: lente de anéis empilhados, moedas R$ com aro e rebites, tecla "Skill" preta brilhante,
  caixa de som, iPhone (traseira com câmeras e tela).
- **Mac retrô com rosto em pixel**: personagem que reage (neutro, piscando, sorriso, piscadela, triste).
- **Mockups de UI** em vidro: barra de input com caret e botão de enviar, cartão de prompt numerado, slider "A — A",
  seletor em roda, timeline de edição, card de Direct, perfil com grade de reels.
- **Cursor de mouse** que clica (encolhe ~18% no clique), arrasta e seleciona.
- **Áudio visível**: onda de barras espelhadas com cursor de reprodução (linha com pontos), anel de espectro no vinil.

## 8. Som

- Trilha contínua e discreta por baixo da voz.
- **Efeito sonoro só em mudança importante** (troca de cena, clique, pop), nunca em toda vírgula.
- **Pausa antes do resultado** cria expectativa ("Resultado R$ • • • •").
- **Silêncio de verdade** quando o texto fala de silêncio: no original o áudio zera em 64,3–64,6 s ("de silêncio.")
  e cai de novo em ~86,5 s ("sem nem abrir a boca").
- Voz em primeira pessoa, ritmo de conversa, ~2,7 palavras/s.

## 9. Roteiro (estrutura que o estilo pede)

1. **Gancho em pergunta** (0–7 s): contraste "eles × você" ("Por que algumas animações … parecem comerciais da Apple? E as suas …?").
2. **Diagnóstico** (7–25 s): o erro comum, mostrado literalmente (30 linhas de prompt resumidas em 3 palavras).
3. **Ensino com exemplos visuais** (25–64 s): cada regra vira uma demonstração (legenda, verbo, caminho do dinheiro, som, pausa).
4. **Virada + prova** (64–88 s): "foi pra isso que eu criei…", mostrar o produto funcionando.
5. **CTA** (88–96 s): "Comenta PALAVRA" digitada num input + card do Direct, e o loop volta ao começo.

## 10. Proibido (o próprio vídeo critica)

- Fonte cursiva "que ninguém pediu" usada como enfeite.
- Legenda pulando palavra por palavra.
- Efeito sonoro em toda vírgula.
- Ilustrar a palavra solta (falou dinheiro → moeda girando) em vez do caminho.
- Qualquer cor.

## 11. Sobreposições (rodapés, selos para stories)

- Renderize com fundo transparente (`--alpha --query bg=transparent` → `.mov` com canal alfa, para editores de vídeo)
  **e** com fundo verde (`--query bg=green` → `.mp4` para o "chroma key" do CapCut/InShot no celular).
- No modo verde não use sombras nem brilhos translúcidos (deixam halo verde); só elementos opacos.
- Escolha a cor-chave que não aparece no conteúdo: verde (padrão), **azul** se tiver verde (✅), **magenta** se tiver azul/água.
- Versões de chroma key saem **sem desfoque de movimento** (`--mblur 1`) e sem fades de opacidade: o que fica
  semitransparente mistura com a cor-chave. As prévias e o `.mov` transparente podem ter tudo.
- Estilos prontos para "lavagem concluída": `vieira_rodape` (sóbrio), `vieira_concluida` (animado),
  `vieira_concluida_camadas` (profundidade), `vieira_corrida` (velocímetro), `vieira_espuma` (espuma e rodo),
  `vieira_ilha` (Dynamic Island).
- Área segura do Instagram Stories (em 720x1280): evite y < 110 (perfil) e y > 1160 (barra de resposta).
- Mostre o processo terminando, não só a palavra: ex. anel 0→100% que vira o check de "Concluída".

## 12. Camadas em profundidade ("zoom de trás")

Variante cinematográfica (ver `projects/vieira_concluida_camadas` e `engine/depth.js`):
- cada peça tem distância `d` ao plano de foco; a escala é `f/(f+d)` em direção ao ponto de fuga (f = 900, fuga em 360,600);
- **desfoque de profundidade**: nítido só em `d = 0` (≈0,011 px por unidade, teto 16 px) e névoa ao longe;
- tudo **chega de trás** com `outQuint` (rápido longe, desacelera longo no foco); letras chegam uma a uma, com atraso;
- logos chegam **explodidas em camadas à frente da placa** e se fundem nela;
- no encaixe, a camada recua um pouco e volta (`240·sen(πp)`), o que dá a sensação de espaço;
- no loop, a câmera deriva devagar (±16 px) e as camadas com profundidades diferentes criam parallax;
- sem tremida e sem quique duro: só `outQuint`, `inOutQuint` e `inOutSine`;
- entrega em **60 fps com desfoque de movimento** (`--fps 60 --mblur 2`).

## 13. Mapa de beats da réplica (referência de ritmo)

| Tempo (s) | Narração | Visual | Saída |
|---|---|---|---|
| 0,0–2,0 | "Por que algumas animações feitas no Claude" | lente de anéis gira, estrela se forma; "Por que" → "animações" → "Claude" | zoom na lente |
| 2,0–4,9 | "parecem comerciais da Apple? E as suas" | iPhone: câmera → traseira → perfil → frente; "E as suas?" digitado na tela | zoom na tela (vira branco) |
| 4,9–7,3 | "ficam com aquela cara de vídeo feito por I.A" | "E as suas?" gigante; Mac com rosto pisca e dá piscadela; "com cara de I.A?" | zoom na tela do Mac |
| 7,3–9,0 | "Porque, olha só" | textura CRT → barra "Descreva a cena" digitada | pílula vira cartão |
| 9,0–12,6 | "30 linhas de prompt descrevendo uma cena" | cartão de vidro com 30 linhas numeradas; "30 / linhas de prompt" | cartão encolhe |
| 12,6–15,0 | "toda a direção criativa … em 3 palavras" | "direção criativa" com sublinhado; "3 palavras" | encolhe |
| 15,0–16,5 | "Deixa mais profissional." | letra a letra + sublinhado com brilho | zoom-out |
| 16,3–19,7 | "torcer pro Claude ter o mesmo gosto que você" | logo Claude + seletor de fontes girando; "mesmo gosto?" | resto some, cursiva cresce |
| 19,5–21,7 | "fonte cursiva que ninguém pediu" | "Profissional" cursivo, sublinhado, depois riscado | empurra para cima |
| 21,5–23,7 | "legenda pulando palavra por palavra" | as palavras pulam (demonstra o erro) | empurra |
| 23,6–25,9 | "efeito sonoro até na vírgula" | pontinho cai e vira vírgula gigante com anéis | íris branca |
| 25,9–29,0 | "a cor e o tamanho do texto" | "Legenda" selecionada; cursor clica a cor e arrasta o tamanho | zoom-out |
| 28,8–31,8 | "aquela palavra que muda o sentido da frase" | caixa de seleção varre "palavra"; "sentido." sublinhado | empurra |
| 31,6–34,6 | "Entre faturei 100 mil e lucrei 100 mil" | "Faturei" troca por "Lucrei" | íris escura |
| 34,1–36,7 | "a diferença tá no verbo" | "Lucrei" em caixa branca, depois a caixa é apagada | — |
| 36,5–39,6 | "vendedor de curso … letra pequena" | "Lucrei" encolhe até virar letra pequena; cursor aponta | desfoca |
| 39,3–42,0 | "nas animações, um erro muito comum" | filme com bolas de basquete; a bola vira o "o" de "erro" | empurra |
| 42,0–43,8 | "ilustrar uma palavra solta" | "solta" se solta e cai | — |
| 43,6–46,9 | "Falou em dinheiro? … moeda girando" | "dinheiro" se espalha; moeda R$ gira | fundo clareia via cinza |
| 46,9–51,6 | "o caminho … quanto entrou, pra onde foi" | moedas caem e empilham; "Entrou R$ 100 mil"; explosão "← Custos / Taxas →" | — |
| 51,3–53,0 | "quanto realmente sobrou" | uma moedinha; "Sobrou" | fundo escurece, moeda vira caixa de som |
| 52,8–55,1 | "a mesma coisa vale pros efeitos sonoros" | caixa de som com anel de marcas | zoom |
| 55,0–57,1 | "chamar a atenção" | onda sonora com cursor e brilho | íris branca |
| 57,0–58,4 | "pra uma mudança importante" | onda escura no claro | onda vira pausa |
| 58,2–62,0 | "uma pausa antes de mostrar o resultado" | "II Pausa" → colchetes → "Resultado R$ • • • •" | reticências viram moeda |
| 61,8–64,6 | "cabe um minuto de silêncio" | moeda → relógio "01:00 de silêncio." (áudio zera) | cortina diagonal |
| 64,5–68,1 | "tirar essa cara de edição feita por I.A" | Mac reage e fica triste; cursor apaga "feita por I.A"; Mac se desintegra | — |
| 67,9–70,4 | "criar uma skill pro Claude" | tecla "Skill" cai e assenta | zoom na tecla |
| 70,3–75,3 | "todos os reels … feitos por I.A" | perfil + grade de reels trocando; vira timeline | — |
| 75,0–77,9 | "animações em 2D e 3D" | "2D" chapado cresce; "3D" extrudado cromado | sai pela direita |
| 77,5–79,5 | "sincroniza os efeitos sonoros" | onda com cursor | onda se enrola |
| 79,2–83,4 | "até a música … é ela que escolhe" | vinil girando com espectro radial; nome da faixa | zoom no selo |
| 83,2–88,6 | "sem nem abrir a boca … essa voz é clonada" | avatar + microfone (riscado); avatar = avatar pontilhado | desfoca |
| 88,4–92,6 | "processo configurado dentro da skill, pronto" | hub da Skill (Aa, onda, nota, cubo) → check "Pronto pra usar." | sobe e some |
| 92,4–95,4 | "comenta EDIÇÃO" | input digita "EDIÇÃO", cursor clica enviar, aviãozinho voa | — |
| 95,2–96,7 | "te mando o link … no Direct" | card do Direct "Skill de edição / Abrir link" | estrela → lente (loop) |
