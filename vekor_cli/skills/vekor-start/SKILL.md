---
name: vekor-start
description: Define um jogo novo com o usuário e grava o resumo em design/brief.md. Use no começo de um projeto ou quando a ideia do jogo ainda está vaga.
---

# Começar um jogo

Objetivo: uma primeira versão jogável o quanto antes, com o que é essencial decidido.

1. Leia `design/brief.md`, `data/tuning.json` e `game/sim/world.lua` para saber o que já existe.
2. Pergunte só o que muda o jogo e ainda não foi dito, tudo de uma vez: o que o jogador faz a cada segundo; como ganha e perde; 2D ou 3D; plataforma; uma referência de clima visual. Sugira uma resposta para cada item.
3. Preencha `design/brief.md`. Mantenha uma página. Em "Fora da primeira versão", ponha tudo o que não testa a diversão.
4. Troque as regras do modelo pelas do jogo: siga `vekor-feature`, começando pela ação principal com formas simples.
5. Rode `vekor verify`, abra as capturas e mostre ao usuário. Só depois invista em arte, som e conteúdo.

Pronto quando: dá para jogar do menu ao fim, há um cenário de vitória e um de derrota, e o usuário viu as imagens.
