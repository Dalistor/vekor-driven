---
name: vekor-ui
description: Cria ou corrige menus, HUD, telas e textos do jogo, com idiomas e tamanhos de tela. Use para qualquer interface dentro do jogo.
---

# Interface

- Construa com `vekor.ui` (`ui.box`, `ui.text`) em `game/gui/`. Só lê o estado; ações voltam pela máquina de estados.
- Todo texto vem de `i18n.t("chave", { valor = 1 })`, com a chave em todos os arquivos de `locale/`. `vekor check` acusa texto fixo e chave que falta.
- Prenda os elementos às bordas com `xanchor` e `yanchor`. Texto sobre o cenário precisa de fundo.
- Letras com pelo menos 19 unidades em 720 de altura. Não use só cor para dar uma informação.
- Tudo precisa funcionar com teclado e controle. O item selecionado tem de ser óbvio.
- Na partida, mostre só o que muda a próxima decisão. O resto vai para a pausa.
- Fonte: a `label` cobre português e inglês. Para outro alfabeto, crie outra fonte com licença registrada.

Confira com um cenário que fotografe cada tela, e outra vez em tela estreita com `"size": [720, 1280]` se o jogo for para celular. Interface grande, com listas e rolagem: avalie a biblioteca Druid (`docs/ferramentas.md` do vekor-driven).
