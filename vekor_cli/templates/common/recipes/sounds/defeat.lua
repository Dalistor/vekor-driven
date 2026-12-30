return { kind = "sound", rate = 22050, length = 1.4, params = {}, build = function(s)
	for i, f in ipairs({ 392, 349.23, 311.13, 233.08 }) do
		s:tone({ freq = f, to = i == 4 and f * 0.94 or f, wave = "triangle", at = (i - 1) * 0.2, dur = i == 4 and 0.75 or 0.24, gain = 0.45, harmonics = { 0.25 } })
	end
	s:lowpass(2600):normalize(0.6)
end }
