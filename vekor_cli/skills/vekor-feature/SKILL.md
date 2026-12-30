---
name: vekor-feature
description: Acrescenta ou muda uma mecânica do jogo (regra, inimigo, item, fase, pontuação) com regras puras, teste, cenário e visual. Use para qualquer pedido que mude como o jogo funciona.
---

# Criar uma mecânica

Ordem que evita retrabalho: número, regra, teste, visual, cenário.

1. **Números** em `data/tuning.json`, nunca dentro do código.
2. **Regra** em `game/sim/`. Lua puro: sem `go`, `msg`, `vmath` nem relógio. Recebe `dt` e a entrada; sorteios só com `w.rng`. O que aconteceu vira evento: `w.events[#w.events + 1] = { name = "gem", x = x, y = y }`.
3. **Teste** em `tests/`: uma função por comportamento (`t.eq`, `t.near`, `t.ok`, `t.note`). `vekor test` responde em menos de um segundo.
4. **Equilíbrio**: se muda a dificuldade, simule muitas partidas com o robô de `game/sim/bot.lua` e ajuste os números, não a faixa aceita.
5. **Visual** em `game/view/`: só lê `game/state.lua`. Reage aos eventos com partículas, som e tremor (`vekor-feel`).
6. **Textos** em todos os arquivos de `locale/`.
7. **Cenário** em `scenarios/`: jogue a mecânica nova e fotografe o momento em que ela aparece (`vekor-playtest`).
8. `vekor verify` e olhe as capturas.

Muitos objetos se procurando: use `vekor.grid`. Estados com transições: `vekor.fsm`. Mundo grande: `vekor.stream` para saber o que está perto e `forge.unload` para devolver a memória do resto. O Defold aceita 128 malhas ao mesmo tempo; acima disso, `[mesh] max_count` em `game.project`.
