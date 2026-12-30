# Mudanças

## Ainda sem versão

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
