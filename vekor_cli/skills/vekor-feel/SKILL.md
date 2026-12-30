---
name: vekor-feel
description: Melhora a sensação de jogar: resposta aos comandos, impacto, câmera, animação e recompensa. Use quando o jogo funciona mas parece sem graça, duro ou lento.
---

# Sensação de jogo

Ordem de impacto por esforço:

1. **Resposta**: a ação começa no mesmo passo do comando. Ajuste `acceleration` e `braking` em `data/tuning.json`. Guarde toques um pouco adiantados.
2. **Perdão**: área de colisão do jogador menor que o desenho; tempo sem dano depois de um golpe.
3. **Impacto**: cada evento importante recebe som, partículas, clarão e tremor. `state.feel.hit(tremor, congelamento)`, por exemplo 0,12 para coletar e 0,7 com 0,08 s para dano.
4. **Câmera**: segue com `num.damp`, mostra mais do lado para onde o jogador vai e nunca treme sozinha.
5. **Animação**: inclinar ao correr, esticar ao saltar, crescer ao nascer. Curvas, nunca velocidade constante.
6. **Recompensa**: tom do som sobe em sequência; o número do placar pulsa.

Exagere uma vez, veja, e reduza pela metade. Tremor e clarões precisam poder ser desligados: respeite `state.settings.values.shake`.

Os efeitos ficam em `game/view/`: nada disso muda o resultado da partida. Só os itens 1 e 2 são regras, com teste. Confirme com `vekor play`, fotografando o instante do impacto.
