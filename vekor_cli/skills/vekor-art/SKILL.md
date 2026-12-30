---
name: vekor-art
description: Cria ou ajusta modelos 3D e desenhos 2D como receitas em código, ou converte arquivos .glb em receitas. Use para personagens, objetos, cenários, ícones e troca de estilo visual.
---

# Modelos em código

Uma receita em `recipes/models/<nome>.lua` descreve o objeto. A compilação deixa o resultado montado em `/forged`, e o jogo só carrega.

```lua
return { kind = "model", params = { color = "#ffb703", seed = 1 }, variants = { { seed = 2 } }, build = function(m, p, rng)
	m:capsule({ r = 0.42, h = 1.15, at = { 0, 0.78, 0 }, color = p.color })
	m:both_sides(function() m:sphere({ r = 0.1, at = { 0.2, 1, 0.3 }, color = "#ffffff", glow = 1 }) end)
	m:ground_shade(0.3)
end }
```

- Formas: `box` (com `bevel`), `cylinder`, `sphere`, `capsule`, `torus`, `lathe` (perfil girado), `extrude` e `shape` (contornos, para 2D use `z` como camada).
- Arrumação: `at`, `rot` em graus, `scale`, `group`, `around(n, fn)`, `both_sides`. Acabamento: `rough`, `paint`, `ground_shade`.
- Medidas em metros, Y para cima, base em y = 0, frente para +X como o `player` do modelo.
- `variants`: cada versão usada no jogo. As que faltam são montadas durante a partida, e `vekor play` as lista.

## Passos

1. Defina a paleta (4 a 6 cores) e a silhueta. O objeto precisa ser reconhecido pequeno e sem cor.
2. Escreva a receita, rode `vekor forge preview <nome>` e abra a imagem. Corrija proporção antes de detalhe. Repita até ficar bom.
3. Veja no jogo com `vekor play`: distância, contraste com o chão e luz mudam tudo.
4. `vekor forge list` mostra triângulos. Referência: item 50 a 300, personagem 500 a 2.500, cenário grande até 6.000.

## Arquivos prontos

`vekor forge import modelo.glb --triangles 3000` converte. Texturas viram cor por triângulo e animações se perdem. Para personagem com esqueleto ou textura detalhada, mantenha o .glb em `assets/`, registre com `vekor assets add` e use um componente `.model`.
