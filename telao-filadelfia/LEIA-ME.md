# Telão da Congregação Filadélfia

Duas páginas para o telão: o relógio de Manaus e os slides que passam sozinhos. Nas duas, a contagem da virada entra às 23:59:50 de 31/12/2026.

| Arquivo em `fonte/` | Para que serve |
| --- | --- |
| `web/relogio.html`, `web/slides.html`, `web/slides.js` | as páginas; cada slide é um item da lista `SLIDES` |
| `web/comum.js`, `web/comum.css` | hora de Manaus, vídeo da virada, mostrador e botões |
| `mostrador3d.py`, `pecas.py` | relógio em 3D (Blender) e as imagens da página |
| `templo3d.py`, `templo_comp.py` | fachada do logo em 3D com a porta abrindo |
| `verde.py` | passa o vídeo da virada para o verde da igreja |
| `montar.sh` | junta tudo na pasta do site |
| `foto.mjs`, `folha.mjs`, `teste_*.mjs` | conferência no navegador |

Dias, horário e endereço do slide `cultos` vêm da descrição do Instagram da igreja. Os vídeos da retrospectiva saem de `triptico.py`, que usa o `grade.py` do vídeo de Natal. Fotos e vídeos não ficam neste repositório.
