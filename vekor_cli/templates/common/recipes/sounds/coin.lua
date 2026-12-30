return { kind = "sound", rate = 22050, length = 0.35, params = { freq = 988 }, build = function(s, p)
	s:tone({ freq = p.freq, wave = "square", dur = 0.07, gain = 0.3, decay = "hold" })
	s:tone({ freq = p.freq * 1.335, wave = "square", at = 0.07, dur = 0.27, gain = 0.32 })
	s:tone({ freq = p.freq * 2.67, at = 0.07, dur = 0.2, gain = 0.14 })
	s:normalize(0.6)
end }
