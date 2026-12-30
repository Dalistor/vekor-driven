---
name: run
description: Executa uma spec aprovada do jogo com o time de subagentes, junta o trabalho e comprova as regras do contrato.
---

# run

Uma spec por vez. Sem ID, mostre as pendentes e peça a escolha.

## 1. Antes

1. Leia a spec e o contrato que ela cita. Os dois precisam estar aprovados em `/contracts`; se não estiverem, peça isso ao usuário e pare. Não contorne fazendo você mesmo.
2. Confira se as dependências estão prontas e rode `vekor verify`: o jogo tem que começar funcionando. Se já falha, diga antes de mexer.
3. Mude **Status** para `Em andamento`.

## 2. Executar

Leia `vekor-team/SKILL.md`. Delegue cada task ao papel dela com `delegate_task`: `title` com o ID da spec (`master/0001-nome · Task 01 rules`), `files` com a posse, `task` com o pacote completo. Tasks independentes vão juntas; as que dependem de outra esperam ela ser juntada. Use o menor modelo que dá conta: receita ou texto bem descrito vai para o mais rápido; regra delicada, para um maior.

Uma task pequena de um papel só pode ser feita por você.

Detalhe técnico muda dentro da autonomia: registre em "Diferença entre plano e resultado". Mudou regra, objetivo ou limite: pare essa parte, escreva a nova versão do contrato e peça aprovação.

## 3. Conferir cada entrega

1. Leia o que mudou, compare com o "Pronto quando" e junte com `merge_agent_work`. Reprovado: devolva com o motivo ou descarte.
2. Depois de juntar, `vekor verify` no conjunto. Abra as capturas: "passou" não quer dizer que ficou bom.
3. A mesma falha duas vezes: pare e investigue a causa.
4. Marque a task no checklist.

## 4. Terminar

1. `vekor contracts`: toda regra da spec sai `comprovada` ou `depende de uma pessoa`. Nunca mude regra, teste ou cenário só para passar.
2. **Status**: `Concluída` se tudo foi comprovado; `Em revisão` se falta o usuário jogar, olhar ou ouvir.
3. Conte ao usuário, em palavras simples: o que mudou no jogo, a versão (`vekor versions`), as capturas, o que falta ele conferir e o que ficou diferente do plano. Convide para jogar com `vekor run`.

Commit, envio e publicação só com pedido do usuário.
