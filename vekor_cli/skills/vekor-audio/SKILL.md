---
name: vekor-audio
description: Cria efeitos, ambientes sonoros e avisos como receitas em código, e usa sons prontos no formato original. Use para qualquer pedido de som ou música.
---

# Som

Receita em `recipes/sounds/<nome>.lua`:

```lua
return { kind = "sound", rate = 22050, length = 0.35, params = { freq = 988 }, build = function(s, p)
	s:tone({ freq = p.freq, wave = "square", dur = 0.07, gain = 0.3, decay = "hold" })
	s:noise({ dur = 0.1, gain = 0.4, lowpass = 3000, lowpass_to = 400 })
	s:normalize(0.6)
end }
```

- Camadas: `tone` (freq, to, wave, vibrato, fm, harmonics), `noise` (lowpass, highpass, swell), `pluck`. Efeitos: `lowpass`, `drive`, `echo`, `loop`, `normalize`.
- Ganho: subir de tom = positivo; descer = negativo. Impacto = ruído curto + tom grave que cai. Interface: menos de 0,15 s.
- Ambiente: `loop = true`, terminar com `s:loop(1)`, 11025 Hz e volume baixo.

## Passos

1. Liste os eventos do jogo que ainda estão mudos. Os mais frequentes precisam ser os mais discretos.
2. Escreva a receita e rode `vekor forge preview <nome>`. Confira na resposta: `clipped=0` e pico até 0,9. A imagem mostra onda e frequências.
3. Ligue o som: componente `sound` com `/vekor/forge/silence.wav`, `forge.sound("#nome", "nome")` no início e `audio.play("#nome", { vary = 0.06 })` no evento.
4. Peça ao usuário para ouvir. Você não ouve: diga isso em vez de afirmar que soa bem.

## Sons prontos

Fala, música, gravações e efeitos baixados ficam **no formato original, sem conversão**.

1. Copie para `assets/` e registre: `vekor assets add assets/fala.ogg --license ... --source ...`.
2. Aponte o componente `sound` direto para o arquivo (`sound: "/assets/fala.ogg"`) e toque com `audio.play("#fala")`. Não use `forge.sound`.
3. O Defold toca `.wav` e `.ogg`. Ele não toca `.mp3`: peça ao usuário o som em `.wav` ou `.ogg` na origem. Não converta por conta própria.
4. Para fala e música, prefira pedir `.ogg`: fica bem menor.
