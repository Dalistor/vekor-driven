---
name: essentials
description: Critérios de código, testes e desempenho de um jogo vekor, entregues a todo executor.
metadata:
  visibility: internal
---

# Essenciais de código, testes e desempenho

Instruções do usuário e do `AGENTS.md` do jogo prevalecem; o estilo local vence a preferência genérica.

## Código

- **Antes de editar:** defina o que muda para o jogador, o menor pedaço útil e a verificação que o prova. Procure antes de escrever: pode já existir.
- **Lugar:** regra em `game/sim/` (Lua puro, sem API do Defold, sorteio só com `w.rng`); número em `data/`; o que se vê em `game/view/`; tela em `game/gui/`; texto em `locale/`; modelo e som em `recipes/`. O visual lê o estado e reage a eventos, nunca decide regra.
- **Um trabalho por função e por arquivo.** Arquivo novo só quando nenhum existente é dono do assunto. Ligue por completo: arquivo que ninguém usa é código morto.
- **Menor mudança:** toda linha alterada vem do pedido. Sem renomear, reformatar ou melhorar de carona; problema fora do escopo é relatado.
- **Nada inventado:** função do Defold se confere com `vekor docs <nome>`. Sem valor de mentira nem "depois eu ligo".
- **Nomes** dizem a intenção; comentário explica o porquê. Erro nunca é engolido.
- `vekor/`, `forged/`, `recipes/index.lua`, `versions.jsonl` e `build/` são gerados: não edite.

## Testes

- Toda regra nova do jogo tem um teste em `tests/`; ajuste visual tem um cenário ou uma captura, não um teste.
- Teste pela regra que o jogador percebe, com semente fixa. Não teste detalhe interno nem o mesmo ponto duas vezes.
- Nunca enfraqueça teste, cenário ou contrato para passar. Número que muda o equilíbrio muda em `data/`.

## Desempenho

- Nada de criar tabela, texto ou objeto a cada quadro no laço principal. Muitos objetos iguais são desenhados juntos.
- Objeto distante tem versão com menos detalhe; objeto fora do alcance não é desenhado.
- Meça antes e depois, e diga onde mediu.

## Conferir e relatar

Rode a verificação do seu papel, cite o resultado e diga o que não rodou. Abra as capturas: "passou" não quer dizer que ficou bom. Releia a diferença procurando edição alheia ao pedido.
