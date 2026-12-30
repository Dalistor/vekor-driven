return { kind = "sound", rate = 22050, length = 1.6, params = {}, build = function(s)
	for i, f in ipairs({ 523.25, 659.25, 783.99, 1046.5 }) do
		s:tone({ freq = f, wave = "triangle", at = (i - 1) * 0.12, dur = i == 4 and 1.0 or 0.3, gain = 0.4, harmonics = { 0.3, 0.12 } })
	end
	for _, f in ipairs({ 523.25, 659.25 }) do s:tone({ freq = f, at = 0.36, dur = 1.0, gain = 0.2 }) end
	s:echo(0.16, 0.28):normalize(0.7)
end }
