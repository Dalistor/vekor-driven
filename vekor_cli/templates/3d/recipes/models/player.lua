-- Small robot, 1.5 m tall, faces +X
return { kind = "model", params = { color = "#ffb703" }, build = function(m, p)
	m:capsule({ r = 0.42, h = 1.15, at = { 0, 0.78, 0 }, color = p.color })
	m:cylinder({ r = 0.445, h = 0.12, at = { 0, 0.62, 0 }, sides = 20, color = "#3b3f58" })
	m:sphere({ r = 0.30, at = { 0.2, 1.02, 0 }, scale = { 0.9, 0.62, 1.12 }, color = "#1b1e2e" })
	for _, z in ipairs({ 0.13, -0.13 }) do
		m:sphere({ r = 0.065, at = { 0.455, 1.04, z }, rings = 6, sides = 10, color = "#8be9fd", glow = 1 })
		m:capsule({ r = 0.13, h = 0.42, at = { 0, 0.2, z * 1.6 }, rings = 3, sides = 10, color = "#3b3f58" })
		m:capsule({ r = 0.10, h = 0.52, at = { 0.02, 0.72, z * 3.9 }, rot = { z > 0 and -14 or 14, 0, 0 }, rings = 3, sides = 10, color = "#e09f00" })
	end
	m:cylinder({ r = 0.025, h = 0.28, at = { 0, 1.45, 0 }, sides = 6, color = "#3b3f58" })
	m:sphere({ r = 0.075, at = { 0, 1.6, 0 }, rings = 6, sides = 10, color = "#ff5d73", glow = 0.8 })
	m:ground_shade(0.3)
end }
