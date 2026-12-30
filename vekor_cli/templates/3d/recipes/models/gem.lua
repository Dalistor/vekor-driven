return { kind = "model", params = { color = "#2dd4bf" }, build = function(m, p)
	m:lathe({ profile = { { 0, -0.55 }, { 0.36, 0.08 }, { 0.24, 0.34 }, { 0, 0.40 } }, sides = 6, faceted = true, color = p.color, glow = 0.45 })
	m:paint(function(_, y, _, nx, _, _, r, g, b) local k = 0.8 + 0.25 * nx + 0.25 * y; return r * k, g * k, b * k end)
end }
