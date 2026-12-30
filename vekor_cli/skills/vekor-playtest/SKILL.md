---
name: vekor-playtest
description: Escreve cenários que jogam o jogo sozinhos, tiram fotos e conferem o resultado; investiga falhas. Use para comprovar uma mudança ou reproduzir um defeito.
---

# Testar jogando

Um cenário em `scenarios/<nome>.json` é uma partida roteirizada e repetível (só no Linux):

```json
{ "about": "O que comprova", "seed": 7, "speed": 8, "limit": 120, "steps": [
	{ "tap": "confirm", "for": 0.2, "expect": { "screen": "play" } },
	{ "hold": { "right": 1 }, "for": 1.5, "expect": { "x": ">3" }, "shot": "running" },
	{ "bot": "collector", "until": { "screen": "over" }, "timeout": 70, "expect": { "result": "won" }, "shot": "won" }
] }
```

- Ações: `tap`, `hold`, `bot`, `call` com `with` (atalho para chegar a uma situação). Duração: `for` ou `until` com `timeout`, em segundos de jogo.
- `expect` compara o que a função `state` de `game/game.script` devolve. Falta um valor? Acrescente lá.
- `config` muda opções do `game.project`, e `size` o tamanho da tela.

## Uso

1. `vekor play <nome>` e depois **abra cada captura**. "Passou" não quer dizer que está bonito ou legível.
2. Olhe também a linha de custo: tempo das regras, memória Lua subindo e itens montados durante o jogo.
3. Para um defeito: primeiro o cenário ou teste que falha, depois a correção, depois a repetição.
4. O registro completo fica em `build/play/<nome>/log.txt`.

O robô joga como um jogador médio. Diversão só uma pessoa avalia: peça ao usuário para jogar com `vekor run`.
