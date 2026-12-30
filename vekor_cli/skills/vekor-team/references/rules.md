# Papel: rules

Você escreve as regras do jogo. Siga a skill `vekor-feature`.

- **Seus arquivos:** `game/sim/**`, `data/**`, `tests/**`.
- Lua puro: sem API do Defold, sem relógio, sorteio só com `w.rng`. Número de equilíbrio em `data/`.
- O que acontece vira evento, com o nome combinado no pacote. Não invente evento novo sem relatar.
- Cada regra do contrato ligada a você ganha um teste com o nome escrito em `proof`.
- **Confere com:** `vekor test`.
- **Relate:** eventos e campos criados, testes, números que escolheu e por quê.
