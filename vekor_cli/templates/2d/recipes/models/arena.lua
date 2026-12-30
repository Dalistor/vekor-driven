local mesh = require "vekor.forge.mesh"
return { kind = "model", params = { half_width = 15, half_height = 8 }, build = function(m, p, rng)
	local w, h = p.half_width, p.half_height
	m:shape({ outline = mesh.rect(w * 2 + 0.7, h * 2 + 0.7, 1.0, 6), color = "#4b5178" })
	m:shape({ outline = mesh.rect(w * 2, h * 2, 0.7, 6), color = "#1d2138", z = 0.1 })
	for x = -w + 1, w - 1, 2 do for y = -h + 1, h - 1, 2 do m:shape({ outline = mesh.rect(1.86, 1.86, 0.18, 2), at = { x, y, 0.2 }, color = rng:pick({ "#22273f", "#242a45", "#20243b" }) }) end end
end }
