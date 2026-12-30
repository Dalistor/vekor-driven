# Forja: objetos e sons em código

Cada objeto ou som é uma **receita** em Lua. Na compilação, a receita vira um arquivo já montado, e o jogo só carrega.

```
recipes/models/tree.lua -> vekor build -> /forged/tree.png -> decodificador nativo do Defold -> placa de vídeo
```

A imagem não é uma foto: cada coluna é um vértice, e as quatro linhas guardam posição (16 bits), direção e cor. São 16 bytes por vértice. O motor decodifica a imagem em código nativo, sem laço em Lua. Sons ficam prontos em `.wav`.

Versões que não estão em `variants` ainda são montadas na hora. É útil para conteúdo que só existe durante a partida.

## Medições

Defold 1.14.0, Linux, vídeo por software. Mediana de 5 aberturas. "Convertidos" são 8 veículos (cerca de 79 mil triângulos) e 5 sons do simulador de direção. "Criados em código" são os 13 itens do modelo 3D.

| | Dados no pacote | Preparar os itens | Abrir o jogo | Memória |
| --- | --- | --- | --- | --- |
| Convertidos, arquivo .glb/.wav | 1,46 MB | no motor | 234 ms | 136,8 MB |
| Convertidos, montados na abertura | 0,45 MB | 455 ms | 698 ms | 148,7 MB |
| **Convertidos, forja atual** | 1,49 MB | 22 ms | 263 ms | 148,8 MB |
| Criados em código, arquivo .glb/.wav | 0,57 MB | no motor | 199 ms | 125,9 MB |
| Criados em código, montados na abertura | 0,11 MB | 114 ms | 343 ms | 129,8 MB |
| **Criados em código, forja atual** | 0,54 MB | 3 ms | 229 ms | 126,8 MB |

## O que isso quer dizer

- A forja atual **empata** com arquivos prontos em itens comuns. Ela não é mais leve que um .glb.
- Em modelos pesados o resultado varia: 12 MB a mais nos veículos, 3,5 MB a menos na casa (abaixo). Os vértices não são compartilhados entre triângulos, então formas arredondadas perdem e formas retas ganham. Meça no seu caso.
- O ganho está em outro lugar: a IA cria e corrige objetos por texto, uma receita gera muitas versões, não há texturas, e o jogo fica pequeno. O exemplo 3D inteiro tem 6,4 MB no Linux e 3,8 MB na web, quase tudo do próprio Defold.
- Montar na abertura economiza de 3 a 5 vezes nos dados, mas gasta mais tempo e memória. Por isso deixou de ser o padrão.

## Mundos grandes: do SSD para a memória e de volta

O arquivo montado já fica no SSD, dentro do jogo. A placa de vídeo só desenha o que está na memória, então a regra é ler o que está perto e devolver o que ficou para trás:

```lua
go.delete(id)
forge.unload("kitchen")
```

Não é preciso reservar espaço no SSD nem gravar uma segunda cópia: ler de novo o arquivo do jogo leva milissegundos.

Medido com uma casa de 6 cômodos e 59 mil triângulos, modelada no Blender e convertida:

| Casa inteira carregada | Dados | Abrir | Memória |
| --- | --- | --- | --- |
| Modelos .glb | 1,15 MB | 257 ms | 141,5 MB |
| Forja | 1,13 MB | 263 ms | 138,0 MB |

E com um bairro de 40 casas iguais, 240 cômodos carregados em separado:

| Bairro | Modelos vivos | Memória do jogo |
| --- | --- | --- |
| Sem descarregar | 113,5 MB | 353 MB, subindo a cada cômodo |
| Só os 6 últimos cômodos | 2,8 MB | 148 MB, estável até a leitura 720 |

Cada leitura levou 2,5 ms (mediana), 5,9 ms no pior caso; um quadro a 60 por segundo dura 16,7 ms. Leia um item por quadro. Limites da medição: vídeo por software, que conta a memória da placa junto com a RAM, e casas de conteúdo igual, que o Defold guarda uma vez só no pacote. Por isso a leitura do SSD em si quase não aparece nesses tempos.

## Converter arquivos

- `.glb`: geometria e cores. Texturas viram uma cor por triângulo; esqueleto e animação se perdem.
- Sons prontos **não são convertidos**: entram no jogo no formato original, em `assets/`, como `.wav` ou `.ogg`. O Defold não toca `.mp3`.

A conversão de sons existiu e foi retirada em dezembro de 2026. Em uma fala de 4 segundos, ela perdia mais qualidade que um .ogg (2,6 a 3,7 dB contra 1,3 dB) e o resultado montado era maior (176 KB contra 19 KB). As medições acima são dessa época e incluem 5 sons convertidos.

Sons escritos em código, como moeda e alarme do jogo de exemplo, continuam existindo.
