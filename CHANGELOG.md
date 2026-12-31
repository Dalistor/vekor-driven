# Mudanças

## 0.2.1

- Corrigido: em conversas longas, o chat cortava aos poucos os resultados antigos de ferramentas, e cada corte reenviava o histórico inteiro fora do cache. Com o cache ativo, o corte só acontece quando libera pelo menos 30% do limite; senão, o vekor resume a conversa de uma vez.

## 0.2.0

- `vekor` sem comando abre o chat do vekor, com Claude, Codex ou OpenRouter: conversas salvas, permissões, subagentes, metas e aprovação. Faz parte do vekor e não depende de outro harness. Conversas, contratos e specs ficam em `.vekor/`, no jogo; preferências e chave, em `~/.config/vekor/`.
- Aviso de versão nova no topo do chat; `/upgrade` instala. Mudanças suas na pasta do vekor nunca são tocadas.
- Logo própria (`docs/brand/`), que se monta na abertura do chat.
- Time de subagentes (`vekor-team`): seis papéis com arquivos próprios. Skills `$spec`, `$run`, `$roadmap`, `$check` e `$goal` feitas para jogos.
- Contratos em que cada regra diz qual teste ou cenário a comprova; `vekor contracts` confere.
- Vários agentes podem compilar ao mesmo tempo: um espera o outro. Na cópia de um subagente, nenhuma versão é numerada.
- Versionamento automático: cada mudança no jogo ganha um número (`0.1.1`, `0.1.2`…) e é compilada uma vez só. `vekor versions` mostra o histórico, guardado em `versions.jsonl`.
- A compilação olha o conteúdo dos arquivos, não a data: salvar sem mudar nada, ou mexer em notas e testes, não compila de novo.
- `forge.unload` devolve a memória de um item; `forge.bytes` diz quanto está carregado.
- Corrigido: as imagens já lidas ficavam na memória até a coleta de lixo do Lua, que não enxerga o tamanho delas.
- `vekor forge import` guarda até 1024 cores por modelo (antes 256), para não perder o sombreamento gravado nas faces.
- Sons prontos ficam no formato original: `vekor forge import` só aceita modelos. `vekor check` avisa sobre formatos que o Defold não toca e não reclama mais de `.wav` grande, além do limite geral por arquivo.

## 0.1.0

- CLI `vekor`: new, doctor, build, run, check, test, play, verify, bundle, forge, assets, docs e upgrade.
- Motor sobre o Defold com regras puras, passo fixo, cenários automáticos e render 3D com sombras, céu e neblina.
- Forja: modelos e sons em código, com o resultado montado na compilação.
- Modelos de jogo 2D e 3D e dez skills.
