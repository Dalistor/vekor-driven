# Ferramentas e skills úteis

Pesquisa de dezembro de 2026. Nada aqui é instalado pelo vekor-driven. Confira a licença de novo antes de lançar. A coluna "PC de referência" considera RTX 3060 de 12 GB, 15 GB de RAM e Blender 4.0.2.

## Defold com IA

| Ferramenta | Para quê | Licença |
| --- | --- | --- |
| [Guia oficial de agentes](https://defold.com/manuals/ai-agents/) e [llms-apis.txt](https://defold.com/llms-apis.txt) | Referência para a IA; o guia diz que MCP não é necessário | |
| [Automation Bridge](https://github.com/defold/extension-automation-bridge) | Oficial: capturas, entrada e inspeção da cena em versões de teste | ver repositório |
| [defold-agent-config](https://github.com/indiesoftby/defold-agent-config) | Skills para arquivos, shaders e API do Defold | CC0 |
| [defold-mcp](https://github.com/Fulviuus/defold-mcp) | Servidor MCP da comunidade | MIT |
| [Claude-Code-Game-Studios](https://github.com/Donchitos/Claude-Code-Game-Studios) | Muitos agentes e skills de produção, para outros motores; bom como referência de processo | MIT |

Bibliotecas: [Druid](https://github.com/Insality/druid) (interface), [Monarch](https://github.com/britzl/monarch) (telas), [defold-event](https://github.com/Insality/defold-event), [DAABBCC](https://github.com/selimanac/defold-daabbcc) (colisão rápida), todas MIT.

## Modelagem

| Ferramenta | Para quê | Licença | PC de referência |
| --- | --- | --- | --- |
| Forja do vekor | Objetos simples e estilizados | | sim |
| [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) | IA controla o Blender; feito por terceiros | GPL-3.0 (não atinge o que você modela) | não testado |
| [Blender Lab MCP](https://www.blender.org/lab/mcp-server) | Oficial do Blender | ver site | precisa do Blender 5.1 ou mais novo |
| [TripoSG](https://github.com/VAST-AI-Research/TripoSG) | Imagem para 3D | MIT | não testado |
| [Hunyuan3D-2](https://github.com/Tencent-Hunyuan/Hunyuan3D-2) | Imagem para 3D | própria, exclui UE, Reino Unido e Coreia do Sul | forma sim (6 GB); com textura não (16 GB) |
| [TRELLIS.2](https://github.com/microsoft/TRELLIS.2) | Imagem para 3D de alta qualidade | MIT, com dependências de licença própria | não: pede 24 GB |
| [meshoptimizer](https://github.com/zeux/meshoptimizer) | Reduzir e compactar malhas | MIT | sim |

## Ambientação e arquivos prontos

| Fonte | Conteúdo | Licença |
| --- | --- | --- |
| [Poly Haven](https://polyhaven.com) | Texturas, céus e modelos, com API pública | CC0 |
| [ambientCG](https://docs.ambientcg.com/license/) | Materiais e céus, com API | CC0 |
| [Kenney](https://kenney.nl/support) | Pacotes completos de 2D, 3D, interface e som | CC0 |
| [Quaternius](https://quaternius.com/faq.html) | Modelos low-poly, muitos animados | CC0 ou QAL, conforme o pacote |
| [awesome-cc0](https://github.com/madjin/awesome-cc0) | Lista de outras fontes | |

## Som

| Ferramenta | Para quê | Licença |
| --- | --- | --- |
| Forja do vekor | Efeitos curtos e ambientes simples | |
| [jsfxr](https://sfxr.me) | Efeitos retrô | Unlicense |
| [Freesound](https://freesound.org) | Gravações reais | varia por arquivo: evite NC |
| [Stable Audio Open](https://huggingface.co/stabilityai/stable-audio-open-1.0) | Efeitos e ambientes por texto | comunitária: uso comercial até US$ 1 milhão por ano |
| [ACE-Step 1.5](https://github.com/ACE-Step/ACE-Step-1.5) | Música por texto | MIT; as fontes divergem sobre a memória, de 4 a 12 GB |
| ElevenLabs | Efeitos, vozes e música | paga por crédito; confira os termos do seu plano |

## Por onde começar

1. Protótipo só com a forja.
2. Arte que faltar: Kenney ou Quaternius, por serem prontos e livres.
3. Céus e materiais: Poly Haven.
4. Música: ACE-Step local ou ElevenLabs, em .ogg.
5. Peça única e importante: Blender com MCP, depois `vekor forge import` ou `.model`.
