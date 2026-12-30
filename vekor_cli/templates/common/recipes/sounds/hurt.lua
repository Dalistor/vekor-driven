return { kind = "sound", rate = 22050, length = 0.45, params = {}, build = function(s)
	s:tone({ freq = 320, to = 60, wave = "saw", dur = 0.4, gain = 0.6 })
	s:noise({ dur = 0.18, gain = 0.6, lowpass = 3500, lowpass_to = 400 })
	s:drive(2.2):normalize(0.8)
end }
