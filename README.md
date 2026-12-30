# vekor-driven

**Um harness para criar jogos com IA sobre o [Defold](https://defold.com).**

Você descreve o jogo; a IA escreve regras, modelos e sons em código, joga sozinha, olha as fotos e corrige. É para jogos o que o Centaur-Driven é para sistemas.

## Instalar

Precisa de Python 3.10+, [Defold](https://defold.com/download/) e, para os testes automáticos no Linux, `xvfb` e `ffmpeg`.

```bash
git clone https://github.com/Dalistor/vekor-driven.git
```

```bash
uv tool install --editable ./vekor-driven
```

```bash
vekor doctor
```

## Primeiro jogo

```bash
vekor new "Meu Jogo" --template 3d
```

Entre na pasta criada, jogue com `vekor run` e abra o seu agente (Claude Code, Codex ou outro) ali. Peça `/vekor-start`.

## Comandos

| Comando | O que faz |
| --- | --- |
| `vekor new`, `run`, `build` | Cria, abre e compila |
| `vekor versions` | Histórico das versões, numeradas sozinhas a cada mudança |
| `vekor check` | Acha erros sem abrir o jogo |
| `vekor test` | Testa as regras em menos de um segundo |
| `vekor play` | Joga os cenários sozinho e tira fotos |
| `vekor verify` | Os três acima |
| `vekor forge list`, `preview`, `import`, `export` | Modelos e sons em código |
| `vekor assets add`, `credits` | Licença e créditos dos arquivos externos |
| `vekor bundle windows` | Versão para distribuir (também linux, macos, web, android, ios) |
| `vekor docs` | Busca na referência do Defold instalado |
| `vekor upgrade` | Atualiza o motor e as skills do jogo |

## Skills

`vekor-start` · `vekor-feature` · `vekor-art` · `vekor-audio` · `vekor-ambience` · `vekor-feel` · `vekor-ui` · `vekor-playtest` · `vekor-performance` · `vekor-release`

## Saiba mais

- [Forja: objetos e sons em código, com medições](docs/forja.md)
- [Arquitetura e limites](docs/arquitetura.md)
- [Ferramentas e skills de modelagem, ambientação e som](docs/ferramentas.md)

Licença [MIT](LICENSE). O Defold tem [licença própria](https://defold.com/license/).
