---
name: spec
description: Transforma um pedido em contrato do jogo (regras que ele garante) e spec (a entrega dividida entre os papéis do time), para o usuário aprovar em /contracts.
---

# spec

Você planeja; não implementa nesta skill. Um ajuste pequeno não precisa de spec: diga isso e faça.

## 1. Entender

Leia `design/brief.md`, os contratos em `.vekor/contracts/`, `data/` e o trecho de `game/sim/` ligado ao pedido. Separe o que já existe, o que foi pedido e o que é suposição sua. Pergunte com `ask_user`, uma por vez, só o que muda o jogo. Sugira uma resposta.

## 2. Contrato: o que o jogo garante

`.vekor/contracts/<id>/v001.json`, um por capacidade (`combate`, `economia`, `fase-1`):

```json
{
  "schema": 1, "id": "combate", "version": 1, "title": "Combate corpo a corpo", "scope": "master", "status": "draft",
  "intent": "O jogador vence por escolher a hora de atacar, não por apertar rápido.",
  "extends": [],
  "boundaries": ["Funciona com teclado e controle", "60 quadros por segundo com 40 inimigos"],
  "autonomy": ["Ajustar números de data/ dentro das regras", "Organizar arquivos e funções"],
  "decisions": [],
  "rules": [{
    "id": "COM-01",
    "description": "Um golpe acerta cada inimigo uma vez só",
    "acceptance": ["Inimigo parado dentro do alcance perde vida uma vez por golpe"],
    "proof": ["test:one_swing_hits_once", "scenario:first_fight"],
    "depends_on": []
  }]
}
```

- Regra é o que o jogador percebe, com aceite que dá para observar. Número de equilíbrio fica em `data/`; no contrato entra só a faixa que não pode ser quebrada.
- `proof` diz quem comprova: `test:<função de tests/>`, `scenario:<arquivo de scenarios/>` ou `person:<o que olhar ou ouvir>`. Diversão, beleza e som são `person`.
- `decisions`: dúvidas abertas. Com alguma aberta não há aprovação. Respondeu? Leve para a regra e retire da lista.
- Grave sempre `draft`, sem `approval`. Contrato aprovado não se edita: crie `v002.json`. Um `id` de regra nunca muda de sentido.

## 3. Spec: a entrega

A menor fatia jogável, do controle à tela. Crie `.vekor/specs/<NNNN-nome>/README.md` com o próximo número livre:

```markdown
# 0001 Primeiro combate

**Data:** AAAA-MM-DD
**Status:** Pendente
**Escopo:** master
**Contrato:** combate@1
**Regras:** COM-01, COM-02
**Dependências:** —
**Solicitação original:** [pedido do usuário]

## Objetivo e demonstração
[Antes e depois para o jogador, e como ver]

## Impacto previsto
[Partes do jogo afetadas; memória, desempenho e tamanho quando mudarem]

## Arquitetura
[A ligação entre os papéis: eventos, campos do estado, receitas e chaves de texto]

## Autonomia e decisões
[Decisões tomadas, com a resposta do usuário]

## Decisões abertas
—

## Tasks

### Task 01 — [objetivo]
**Papel:** rules
**Regras:** COM-01
**Arquivos:** game/sim/**, data/**, tests/**
**Depende de:** —
**Pronto quando:** [verificação e o que ela mostra]

## Validação e integração
`vekor verify` e `vekor contracts` sem falha, capturas conferidas.

## Diferença entre plano e resultado

## Checklist de conclusão
- [ ] Task 01 — [objetivo]
```

Papéis, posse e ordem estão em `vekor-team/SKILL.md`. Duas tasks ao mesmo tempo nunca dividem arquivos.

## 4. Resumo que o usuário aprova

Ao lado, `resumo.md`, em até uma página e sem termos internos: `# [o que muda, em uma frase]`, `## O que você vai ver de diferente`, `## Como vai funcionar`, `## O que não muda`, `## Riscos e cuidados`, `## Como conferir que ficou pronto`. Não esconda custo nem limite que esteja no plano.

## 5. Entregar

Peça ao usuário para abrir `/contracts` e aprovar primeiro o contrato, depois a spec. Um "sim" no chat não substitui a tela. Depois disso, `$run master/<NNNN-nome>`.
