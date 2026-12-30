return { kind = "model", params = { seed = 1 }, variants = { { seed = 2 }, { seed = 3 }, { seed = 4 } }, build = function(m, _, rng)
	for i = 1, 3 do m:sphere({ r = rng:range(0.5, 1.0), rings = 5, sides = 8, faceted = true, at = { rng:range(-0.7, 0.7), 0.1, rng:range(-0.6, 0.6) }, scale = { 1, rng:range(0.7, 1.1), 1 }, color = i == 1 and "#8b8794" or "#77737f" }) end
	m:rough(0.09, rng):ground_shade(0.45)
end }
