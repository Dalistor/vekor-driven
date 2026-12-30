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

## Limites atuais

- `vekor play` só funciona no Linux (Xvfb e ffmpeg). Os outros comandos foram escritos para Windows e macOS, mas só testados no Linux.
- Sem animação por esqueleto na forja. Use `.model` do Defold.
- O vídeo do `play` é por software: não mede quadros por segundo.
