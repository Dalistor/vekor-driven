return { kind = "sound", rate = 22050, length = 0.6, params = {}, build = function(s)
	for i = 0, 1 do s:tone({ freq = 196, to = 233, wave = "triangle", at = i * 0.26, dur = 0.24, gain = 0.5, decay = "linear", attack = 0.02, vibrato = { 11, 0.6 } }) end
	s:echo(0.09, 0.3):normalize(0.5)
end }
