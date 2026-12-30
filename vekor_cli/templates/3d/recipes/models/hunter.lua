return { kind = "model", params = {}, build = function(m)
	m:sphere({ r = 0.46, at = { 0, 0.7, 0 }, rings = 8, sides = 14, color = "#8d1335" })
	m:around(6, function() m:cylinder({ r = 0.13, r2 = 0, h = 0.5, sides = 6, at = { 0.62, 0.7, 0 }, rot = { 0, 0, -90 }, color = "#ef476f" }) end)
	m:cylinder({ r = 0.13, r2 = 0, h = 0.5, sides = 6, at = { 0, 1.32, 0 }, color = "#ef476f" })
	m:torus({ r = 0.40, tube = 0.06, sides = 20, tube_sides = 6, at = { 0, 0.88, 0 }, color = "#ff8fa3", glow = 0.9 })
	m:ground_shade(0.4)
end }
