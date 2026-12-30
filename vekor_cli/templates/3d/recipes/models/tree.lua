return { kind = "model", params = { seed = 1 }, variants = { { seed = 2 }, { seed = 3 }, { seed = 4 } }, build = function(m, _, rng)
	m:cylinder({ r = 0.24, r2 = 0.13, h = 1.6, sides = 7, at = { 0, 0.6, 0 }, color = "#6b4a34" })
	local y, r = 1.5, rng:range(1.25, 1.55)
	for i = 1, 4 do
		m:cylinder({ r = r, r2 = i == 4 and 0 or r * 0.35, h = 1.25, sides = 9, faceted = true, at = { rng:range(-0.06, 0.06), y, 0 }, rot = { 0, rng:range(0, 90), 0 }, color = rng:pick({ "#3f7d4e", "#47895a", "#38704a" }) })
		y, r = y + 0.8, r * 0.74
	end
	m:rough(0.06, rng):ground_shade(0.35)
end }
