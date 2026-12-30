# vekor-driven

Harness em Python (só biblioteca padrão) para criar jogos com IA sobre o Defold. Leia `docs/arquitetura.md` antes de mudar o motor.

- `vekor_cli/`: a CLI. `vekor_cli/lua/`: ferramentas que rodam no LuaJIT do Defold.
- `vekor_cli/engine/vekor/`: motor copiado para cada jogo. Quebra de compatibilidade aqui afeta jogos existentes.
- `vekor_cli/templates/`: jogo inicial (`common` + `2d` ou `3d`). `vekor_cli/skills/`: skills instaladas nos jogos.
- Código em inglês; mensagens, skills e documentação em português simples.
- Sem dependências novas sem necessidade comprovada.
- Testes: `python3 -m unittest discover tests`. Mudou motor ou modelo de jogo: crie um jogo 2D e um 3D fora desta pasta, rode `vekor verify` nos dois e abra as capturas.
- Promessas de desempenho precisam de medição registrada em `docs/forja.md`.
