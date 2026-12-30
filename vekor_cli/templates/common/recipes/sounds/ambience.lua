-- Seamless loop: soft wind over a low chord
return { kind = "sound", rate = 11025, length = 9, loop = true, params = {}, build = function(s)
	s:noise({ gain = 0.22, lowpass = 420, highpass = 90, decay = "hold", swell = { 0.25, 0.6 } })
	for _, f in ipairs({ 110, 164.81, 220 }) do s:tone({ freq = f, gain = 0.10, decay = "hold", vibrato = { 0.25, 0.08 } }) end
	s:loop(1):normalize(0.6)
end }
