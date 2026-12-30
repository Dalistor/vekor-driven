---
name: roadmap
description: Planeja o jogo em marcos jogáveis, em ordem, com critério de saída e as specs que cada marco vai gerar; o usuário revisa e aprova em /contracts.
---

# roadmap

O roadmap diz para onde o jogo vai e em que ordem. Fica acima das specs, não prova que algo foi feito e não traz código.

## 1. Entender

Leia `design/`, contratos, specs, roadmaps em `.vekor/roadmaps/` e o que o jogo já faz. Pergunte com `ask_user`, uma dúvida por vez, só o que muda ordem ou tamanho: plataforma, prazo, duração de uma partida, o que fica fora.

## 2. Marcos

De 3 a 6. Um marco é uma **versão que alguém joga**, não uma lista de tarefas. Ordem que costuma funcionar: a graça do jogo em uma tela só → uma partida completa, com começo e fim → conteúdo → acabamento e publicação. O primeiro é pequeno e responde à maior dúvida: "isto é divertido?".

## 3. Gravar

`.vekor/roadmaps/<id>/README.md`:

```markdown
# [O jogo em uma frase]

**Data:** AAAA-MM-DD
**Status:** Proposto
**Aprovação:** pendente — o usuário aprova em /contracts
**Horizonte:** [até onde vai]
**Solicitação original:** [pedido]

## Visão e ponto de partida
[Para quem é, o que já se joga hoje, o que fica fora]

## Arquitetura
[Partes do jogo e como se ligam, só no nível que os marcos exigem]

## Marcos

### M1 — [O que dá para jogar]
**Depende de:** —
**Critérios de saída:**
- [verificável por teste, cenário ou alguém jogando]
**Specs previstas:**
- [título] — [objetivo em uma linha]
**Contratos:** [IDs ou "novo: capacidade"]
**Riscos:** [risco e o teste barato que o reduz]

## Decisões abertas
—

## Fora do horizonte
[O que ficou de fora de propósito]

## Andamento
```

## 4. Aprovar e acompanhar

Decisão respondida vai para o marco e sai da lista. Peça ao usuário para abrir `/contracts` e aprovar; não escreva o selo. Mudar marco, ordem ou critério depois pede nova aprovação; `## Andamento` não. Cada marco vira specs com `$spec Planeje o marco M1 do roadmap <id>`. Um marco termina quando os critérios foram comprovados.
