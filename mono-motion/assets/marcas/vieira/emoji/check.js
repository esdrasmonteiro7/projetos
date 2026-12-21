// ✅ redesenhado em vetor a partir do emoji enviado (cores amostradas da imagem), nítido em qualquer tamanho.
let N = 0;
export function checkEmojiSVG() {
  const u = ++N;
  return `<svg viewBox="0 0 160 160" width="100%" height="100%">
  <defs>
    <linearGradient id="cg${u}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#3fd24f"/><stop offset=".3" stop-color="#05c20e"/><stop offset="1" stop-color="#00ad00"/></linearGradient>
    <linearGradient id="gl${u}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#9be6a4"/><stop offset="1" stop-color="#9be6a4" stop-opacity="0"/></linearGradient>
  </defs>
  <rect x="3" y="3" width="154" height="154" rx="32" fill="#00961a"/>
  <rect x="8" y="8" width="144" height="144" rx="27" fill="url(#cg${u})"/>
  <path d="M35 8 h90 a27 27 0 0 1 27 27 v-4 a17 17 0 0 0 -17 -13 h-110 a17 17 0 0 0 -17 13 v4 a27 27 0 0 1 27 -27z" fill="url(#gl${u})"/>
  <path d="M40 86 L67 112 L122 46" fill="none" stroke="#008a00" stroke-width="22" stroke-linecap="round" stroke-linejoin="round" opacity=".35" transform="translate(0 4)"/>
  <path d="M40 86 L67 112 L122 46" fill="none" stroke="#ffffff" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/>
</svg>`;
}
