---
name: vekor-ambience
description: Monta o clima de uma cena: luz, céu, neblina, hora do dia, clima e vida no cenário. Use quando a cena parecer vazia, chapada ou sem personalidade.
---

# Ambientação

1. Escolha uma emoção e uma hora do dia. Em 3D, parta de um ambiente de `vekor/render/environment.lua`: `morning`, `noon`, `dusk`, `night`, `overcast`. `environment.blend(a, b, t)` faz a transição.
2. Ambiente próprio: copie a tabela para `game/view/` e mude lá. Luz do sol quente pede sombra fria. A neblina usa a cor do horizonte.
3. Três planos de profundidade: algo perto, a ação no meio e silhuetas ao fundo.
4. Movimento discreto o tempo todo: folhas, poeira, luzes, água. Barato e muda tudo.
5. Som de fundo que combina com a cena (`vekor-audio`).
6. O caminho e os perigos precisam ser o ponto de maior contraste. Cenário não compete com o jogo.
7. Compare variações com `vekor play match --config vekor.environment=night` e olhe as capturas lado a lado.

Em 2D: a mesma lógica com cor de fundo, camadas com velocidades diferentes e uma paleta curta.
