# Arquitetura

## Ideia central

Uma IA trabalha bem quando consegue **ver o resultado do que fez**. Por isso cada camada pode ser conferida por comando, sem abrir o editor.

```
entrada -> regras (Lua puro, 60 passos por segundo) -> estado + eventos -> visual, som e interface
```

| Decisão | Motivo |
| --- | --- |
| Regras sem API do motor | Testam no LuaJIT em milissegundos e simulam milhares de partidas |
| Passo fixo e sorteio com semente | A mesma semente dá a mesma partida: defeitos se repetem |
| Visual só lê o estado | Trocar a arte não muda o resultado do jogo |
| Números em `data/` e textos em `locale/` | A IA ajusta sem mexer na lógica |
| Motor copiado para dentro do jogo | O jogo compila sozinho; `vekor upgrade` atualiza e recusa apagar mudanças locais |

## O que cada verificação faz

- `check`: lê o bytecode do LuaJIT para achar variável global, nome desconhecido e regra que chama o motor. Também confere referências, idiomas, JSON, licenças, glTF e tamanho.
- `test`: funções de `tests/*.lua`.
- `play`: abre o jogo em uma tela virtual, segue os cenários, tira fotos e compara o estado. O jogo só espera a foto; não há servidor nem porta aberta. O código do cenário não roda na versão final.

## Versões

Quem numera é o conteúdo do jogo, não uma pessoa. Em `build`, `run`, `play`, `verify` e `bundle`:

- O começo do número (`0.1`) é o do `game.project`; o fim conta as mudanças. Troque para `0.2` e a conta recomeça em `0.2.1`.
- O número só entra no histórico depois de uma compilação que deu certo. Conteúdo já visto mantém o número que tinha.
- Não contam: notas, `tests/`, `scenarios/`, `design/`, o que está no `.defignore` e o que é gerado (`/forged`).
- `versions.jsonl` vai para o git junto com o jogo. Se duas pessoas numerarem ao mesmo tempo, em ramos diferentes, o mesmo número pode aparecer duas vezes; o campo `id` diz qual é qual.
- O jogo lê o próprio número com `sys.get_config_string("project.version")`.

## Chat e time

O chat é parte do vekor e não procura nem usa outro harness. O código dele nasceu de uma cópia do Centaur-Driven, do mesmo autor, em dezembro de 2026; desde então são projetos separados, e uma correção em um não chega ao outro sozinha.

- **`vekor_cli/chat/`:** tela, conversas, permissões, subagentes, metas e as três ligações com a IA. Só biblioteca padrão. `graphics.py` desenha a marca; `appearance.py`, as cores; `agent.py`, as instruções da IA.
- **`vekor_cli/workspace.py`:** prepara o jogo. Pode repetir: o que já existe fica como está.
- **No jogo, `.vekor/`:** contratos, specs e roadmaps vão para o git; conversas, cópias de trabalho e preferências, não. A pasta `vekor/`, sem ponto, é o motor.
- **No computador, `~/.config/vekor/`:** chave do OpenRouter, permissões e escolhas.
- **Versão nova (`updates.py`):** o chat compara o próprio `__version__` com o do ramo `main` no GitHub. Publicar uma versão é aumentar esse número em `vekor_cli/__init__.py` (o único lugar) e enviar. `/upgrade` faz `git pull --ff-only` na pasta clonada, ou usa o `uv` ou o `pipx` quando foi instalado sem clone. Com mudanças não salvas ou em outro ramo, recusa.
- **Skills:** `$nome` lê direto de `vekor_cli/skills/`, sem cópia no jogo. `.vekor/skills/` é para as que o usuário instalar. Só as `vekor-*` são copiadas para `.agents/` e `.claude/`, porque `spec` e `run` dependem da aprovação que só existe no chat.
- **`vekor_cli/skills/vekor-team/`:** papéis e posse de arquivos. A posse é imposta pelo chat às ferramentas de edição; um comando de terminal não passa por ela.
- **Quem aprova é o usuário**, em `/contracts`. O chat recusa delegar ou iniciar uma spec sem aprovação.
- **`proof` nas regras:** `test:`, `scenario:` ou `person:`. `vekor contracts` roda os dois primeiros; não fica em `verify` porque, no meio do trabalho, regra ainda sem prova é normal.
- Com Git, cada subagente trabalha em uma cópia. Sem Git, dividem a pasta.

## Limites atuais

- O chat funciona em Linux e macOS (no Windows, pelo WSL) e só foi testado no Linux.
- `vekor play` só funciona no Linux (Xvfb e ffmpeg). Os outros comandos foram escritos para Windows e macOS, mas só testados no Linux.
- Sem animação por esqueleto na forja. Use `.model` do Defold.
- O vídeo do `play` é por software: não mede quadros por segundo.
