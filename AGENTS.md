# vekor-driven

Harness em Python (só biblioteca padrão) para criar jogos com IA sobre o Defold. Leia `docs/arquitetura.md` antes de mudar o motor.

- `vekor_cli/`: a CLI. `vekor_cli/lua/`: ferramentas que rodam no LuaJIT do Defold.
- `vekor_cli/engine/vekor/`: motor copiado para cada jogo. Quebra de compatibilidade aqui afeta jogos existentes.
- `vekor_cli/chat/`: o chat (tela, IA, subagentes, aprovação). `vekor_cli/workspace.py`: prepara o jogo para ele. O vekor é independente: não pode precisar de outro harness nem mencionar um no código.
- `vekor_cli/templates/`: jogo inicial (`common` + `2d` ou `3d`). `vekor_cli/skills/`: skills do chat; as `vekor-*` também são instaladas nos jogos. `_internal/` não aparece para o usuário.
- Código em inglês; mensagens, skills e documentação em português simples.
- Sem dependências novas sem necessidade comprovada.
- Testes: `python3 tests/run.py` (todos, em paralelo). `tests/chat/` cobre o chat com uma IA de mentira. Mudou motor ou modelo de jogo: crie um jogo 2D e um 3D fora desta pasta, rode `vekor verify` nos dois e abra as capturas.
- Versão: só em `vekor_cli/__init__.py`. Enviar um número maior ao `main` avisa todos os usuários; junte as mudanças do `CHANGELOG.md` sob ele.
- Promessas de desempenho precisam de medição registrada em `docs/forja.md`.
