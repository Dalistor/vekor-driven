---
name: vekor-performance
description: Mede e reduz uso de processador, memória, placa de vídeo e tamanho do jogo. Use quando o jogo travar, demorar a abrir, pesar demais ou for para celular, web ou máquina fraca.
---

# Desempenho

Meça antes e depois, na mesma cena. Mude uma coisa por vez.

| Sintoma | Onde olhar | O que costuma resolver |
| --- | --- | --- |
| Engasgo ao aparecer algo | `vekor play`: "montados durante o jogo" | pôr a versão em `variants`; `forge.prepare` no início |
| Abertura lenta | milissegundos da forja | menos versões; carregar por fase |
| Regras lentas | "regras: ms por passo" | `vekor.grid`; não criar tabelas a cada passo |
| Memória subindo | "memória Lua" do início ao fim | objetos não apagados; listas sem limite |
| Memória sobe conforme o jogador anda | itens que ficaram para trás | `go.delete` e `forge.unload(nome)`; ler um item por quadro |
| Vídeo lento | menos triângulos, sombras e transparência | `view.shadow_size` 1024 ou 0; `samples` 0; `vekor.stream` |
| Download grande | `vekor bundle` e `/forged` | .ogg para música; `vekor forge import --triangles` |

- Modelo pesado (acima de 6.000 triângulos): prefira reduzir. Formas arredondadas pesam mais como receita que como .glb; meça.
- `forge.detail = 0.5` antes de `forge.start` monta tudo mais simples para máquinas fracas. Nesse caso a montagem acontece na abertura.
- Limites de tamanho: `max_item_mb` e `max_assets_mb` em `game.project`, conferidos por `vekor check`.
- `vekor play` usa vídeo por software: serve para regras e memória, **não** para quadros por segundo. Meça FPS com `vekor run` na máquina de destino.
