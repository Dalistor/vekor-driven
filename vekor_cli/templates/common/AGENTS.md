# {{TITLE}}

Jogo em Defold (Lua) feito com o vekor-driven. A ideia do jogo está em `design/brief.md`.

## Onde fica cada coisa

| Pasta | Conteúdo |
| --- | --- |
| `game/sim/` | Regras em Lua puro: sem API do Defold, sem relógio, sorteio só com a semente |
| `game/view/`, `game/gui/` | Desenho, som e interface: só leem `game/state.lua` |
| `game/game.script` | Liga tudo: entrada, passo fixo de 1/60 s, telas |
| `data/` | Números do jogo |
| `locale/` | Todos os textos, um arquivo por idioma |
| `recipes/` | Modelos e sons em código. `index.lua` e `/forged` são gerados: não edite |
| `assets/` | Arquivos externos, cada um com licença em `manifest.json` |
| `scenarios/`, `tests/` | Partidas automáticas e testes das regras |
| `vekor/` | Motor compartilhado: não edite, `vekor upgrade` substitui |

## Comandos

- `vekor test`: regras, menos de um segundo. Rode a cada mudança em `game/sim` ou `data`.
- `vekor check`: erros de código, referências, textos, licenças e tamanho.
- `vekor play <cenário>`: joga sozinho e tira fotos em `build/play/`. Abra as fotos.
- `vekor verify`: tudo acima. Obrigatório antes de dizer que terminou.
- `vekor versions --files`: versões e o que mudou em cada uma. O número sobe sozinho a cada mudança compilada: não edite `versions.jsonl`; só mude `version` no `game.project` para começar uma fase nova (0.1 → 0.2).
- `vekor forge preview <receita>`: imagem de um modelo ou som.
- `vekor docs <termo>`: referência oficial do Defold instalado. Consulte antes de usar uma função de que não tenha certeza.

## Regras

- Código e nomes em inglês; textos do jogo só em `locale/`.
- Número de equilíbrio vai em `data/`, não no código.
- Toda mecânica nova tem teste ou cenário.
- Sons prontos ficam no formato original (`.wav` ou `.ogg`), sem conversão.
- Só entra em `assets/` o que tem licença conhecida: `vekor assets add`.
- Se uma verificação falhar duas vezes pela mesma causa, pare e investigue em vez de tentar variações.
- Diga o que não foi conferido. Som e diversão dependem de uma pessoa.

As skills `vekor-*` detalham cada tarefa: team, start, feature, art, audio, ambience, feel, ui, playtest, performance, release.
