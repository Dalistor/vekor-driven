---
name: vekor-release
description: Prepara a versão para distribuir: conferência final, créditos, ícone, pacote e página da loja. Use quando o usuário quiser entregar, publicar ou mandar o jogo para alguém.
---

# Lançar

1. `vekor verify` sem falhas e capturas conferidas.
2. `game.project`: título, ícone e começo da versão (`0.1`, `1.0`); o último número é automático, veja em `vekor versions`. Para Android, aumente também `version_code` a cada envio. Troque o nome do modelo onde sobrar.
3. `vekor assets credits`: ponha os créditos obrigatórios em uma tela do jogo. Confirme a licença de cada ferramenta de IA usada.
4. `vekor bundle linux`, `windows`, `web`, `macos`, `android` ou `ios`. Android e iOS pedem assinatura: o usuário informa as chaves, nunca você.
5. Teste o pacote na plataforma de destino. Um pacote gerado não é um pacote testado: diga o que não foi conferido.
6. Confira: abre sem internet, salva e recupera, fecha sem erro, controle funciona, volume e idioma mudam.
7. Página da loja: use capturas reais de `build/play/`.

Publicar, enviar ou criar conta em loja: só com autorização explícita do usuário.
