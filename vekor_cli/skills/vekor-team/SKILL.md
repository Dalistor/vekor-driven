---
name: vekor-team
description: Divide o trabalho do jogo entre subagentes (regras, cena, arte, som, interface, teste), com posse de arquivos e pacote de tarefa. Use ao delegar, ao executar uma spec ou quando o pedido atravessa mais de um papel.
---

# O time

Você, o agente principal, é o **diretor**: fala com o usuário, decide a ordem, junta e confere. Só você muda contrato, spec, `design/`, `AGENTS.md` e `game.project`.

| Papel | Cuida de | Arquivos dele |
| --- | --- | --- |
| [rules](references/rules.md) | Regras, números e testes | `game/sim/**`, `data/**`, `tests/**` |
| [scene](references/scene.md) | Ligar regras, visual e entrada | `game/view/**`, `game/*.*`, `input/**` |
| [art](references/art.md) | Modelos | `recipes/models/**`, `assets/**` |
| [sound](references/sound.md) | Efeitos e música | `recipes/sounds/**` |
| [ui](references/ui.md) | Telas e textos | `game/gui/**`, `locale/**` |
| [playtest](references/playtest.md) | Cenários e defeitos | `scenarios/**` |

`recipes/index.lua`, `forged/` e `versions.jsonl` são gerados: ninguém edita.

## Quando delegar

- Um papel só e poucos arquivos: faça você mesmo. Delegar custa o contexto de novo.
- Dois ou mais papéis, ou muito volume (dez modelos, vinte sons): delegue.
- Dúvida de leitura ("onde a vida diminui?"): subagente só de leitura (`mode: explore`).

## Ordem

1. **Combine a ligação primeiro**: nomes dos eventos, campos do estado, nomes das receitas e chaves de texto. Escreva isso no pacote de todos.
2. `rules` antes. Depois `art`, `sound` e `ui` ao mesmo tempo. Por fim `scene`, que junta, e `playtest`.
3. Som novo com modelo novo: papéis diferentes, então podem ir juntos.

## Pacote de tarefa

Com `delegate_task` (ou a ferramenta de subagentes do seu programa), informe em `files` só os arquivos do papel e, em `task`:

- **Papel:** copie o texto de `references/<papel>.md`.
- **Objetivo:** o que muda para o jogador.
- **Contrato e regras:** o texto das regras que valem, não só o número.
- **Ligação:** eventos, campos, receitas e chaves combinados.
- **Pronto quando:** a verificação e o que ela deve mostrar.

Quem precisa de algo fora dos seus arquivos **pede no relatório**; não contorna. Exemplo: `rules` pede ao diretor um texto novo em `locale/`.

## Conferir

Relatório não é prova. Leia o que mudou, junte (`merge_agent_work` quando houver cópia própria) e rode `vekor verify` **no conjunto**. Abra as capturas. Sem Git, todos dividem a pasta: subagentes rodam só `vekor test` e `vekor forge preview`, e o diretor roda `vekor play`.
