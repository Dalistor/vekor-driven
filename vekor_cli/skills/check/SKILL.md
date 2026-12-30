---
name: check
description: Responde sobre o jogo e o andamento das specs pelos arquivos atuais, sem alterar nada.
---

# check

Somente leitura. Responda à pergunta; não corrija nem planeje junto.

1. Descubra o que foi perguntado: como algo funciona, onde fica, em que pé está uma spec, ou o que falta para um marco.
2. Leia as fontes atuais: `design/`, `data/`, `game/sim/`, `game/view/`, `.vekor/contracts/`, `.vekor/specs/`. Para o andamento, use também `$status`. Muita leitura ampla vai para um subagente `mode="explore"`.
3. Não confunda plano com realidade. Checklist marcado não prova nada: o que prova é `vekor contracts`, `vekor test` e `vekor play`, que você pode rodar.
4. Responda primeiro em uma frase, em palavras simples. Depois, o que sustenta a resposta e o que não deu para confirmar.
5. Achou um defeito? Conte e sugira o próximo passo (`$spec`, `$vekor-playtest` ou uma correção direta). Não mude nada aqui.
