local mesh = require "vekor.forge.mesh"
return { kind = "model", params = { half_width = 15, half_height = 8 }, build = function(m, p, rng)
	local w, h = p.half_width, p.half_height
	m:cylinder({ r = 95, h = 1, sides = 40, at = { 0, -0.80, 0 }, color = "#4d6b3c" })
	m:box({ size = { w * 2 + 1.6, 0.6, h * 2 + 1.6 }, at = { 0, -0.36, 0 }, bevel = 0.15, color = "#5b5563" })
	for x = -w + 1, w - 1, 2 do for z = -h + 1, h - 1, 2 do
		m:box({ size = { 1.94, 0.2, 1.94 }, at = { x, -0.1, z }, bevel = 0.05, color = rng:pick({ "#8a8276", "#80786c", "#938a7d", "#776f65" }) })
	end end
	for _, s in ipairs({ -1, 1 }) do
		m:box({ size = { w * 2 + 1.6, 0.7, 0.5 }, at = { 0, 0.15, s * (h + 0.4) }, bevel = 0.1, color = "#6e6675" })
		m:box({ size = { 0.5, 0.7, h * 2 + 1.6 }, at = { s * (w + 0.4), 0.15, 0 }, bevel = 0.1, color = "#6e6675" })
		for _, d in ipairs({ -1, 1 }) do                                      -- lanterns on the corners
			m:group({ at = { s * (w + 0.4), 0.5, d * (h + 0.4) } }, function()
				m:cylinder({ r = 0.45, r2 = 0.32, h = 1.1, sides = 8, at = { 0, 0.4, 0 }, color = "#4a4450" })
				m:sphere({ r = 0.34, at = { 0, 1.25, 0 }, rings = 8, sides = 12, color = "#ffb454", glow = 1 })
			end)
		end
	end
end }
