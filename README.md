<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo-dark.svg">
  <img src="docs/brand/logo-light.svg" alt="vekor" width="360">
</picture>

# vekor-driven

**Um harness para criar jogos com IA sobre o [Defold](https://defold.com).**

Você descreve o jogo; a IA escreve regras, modelos e sons em código, joga sozinha, olha as fotos e corrige.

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

Entre na pasta criada e jogue com `vekor run`. Para criar com a IA, abra o chat:

```bash
vekor
```

## Chat, time, contratos e specs

O chat faz parte do vekor: não precisa de outro programa além da IA que você escolher (Claude ou Codex, com o login que já está no computador, ou OpenRouter, com uma chave). Na primeira vez, ele pergunta qual usar. O agente principal é o diretor; ele divide o trabalho entre subagentes de regras, cena, arte, som, interface e teste, e cada um só grava nos arquivos do seu papel.

1. `$vekor-start`: define o jogo com você.
2. `$spec quero um chefe no fim da fase`: escreve o **contrato** (o que o jogo garante) e a **spec** (a entrega dividida entre os papéis).
3. `/contracts`: você lê em linguagem simples e aprova com `A`. Sem isso, nada é executado.
4. `$run master/0001-chefe`: o time executa.
5. `vekor contracts`, no terminal: confere cada regra pelo teste ou cenário que a comprova.

Ajuste pequeno não precisa de nada disso: é só pedir. Para um pedido longo, `/goal` trabalha até a condição ser cumprida. Opções do chat vão depois de `--`: `vekor chat . -- --backend claude`.

Prefere outro agente? Abra o Claude Code ou o Codex na pasta do jogo e peça `/vekor-start`; a aprovação em `/contracts` só existe no chat.

## Atualizar

Quando sai uma versão nova, o topo do chat mostra `v0.1.0 → 0.2.0 · /upgrade`. Digite `/upgrade`, abra o vekor de novo e, na pasta de cada jogo, rode `vekor upgrade` para levar o motor novo.

A consulta é feita ao abrir e a cada 6 horas, e só lê o número da versão no GitHub. `VEKOR_UPDATE_CHECK=off` desliga.

## Comandos

| Comando | O que faz |
| --- | --- |
| `vekor` ou `vekor chat` | Abre o chat com o time |
| `vekor contracts` | Confere cada regra dos contratos |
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
| `vekor upgrade` | Atualiza o motor, as skills e o preparo do chat |

## Skills

`vekor-team` · `vekor-start` · `vekor-feature` · `vekor-art` · `vekor-audio` · `vekor-ambience` · `vekor-feel` · `vekor-ui` · `vekor-playtest` · `vekor-performance` · `vekor-release`

Só no chat: `spec` · `run` · `roadmap` · `check` · `goal` · `skill`

## Saiba mais

- [Forja: objetos e sons em código, com medições](docs/forja.md)
- [Arquitetura e limites](docs/arquitetura.md)
- [Ferramentas e skills de modelagem, ambientação e som](docs/ferramentas.md)

Licença [MIT](LICENSE). O Defold tem [licença própria](https://defold.com/license/).
