-- Plays alone, for scenarios and balance tests: goes to the closest gem and keeps away from the hunters.
local M = {}
function M.direction(w)
	local p, best, bd = w.player, nil, 1e9
	for _, g in ipairs(w.gems) do local d = (g.x - p.x) ^ 2 + (g.y - p.y) ^ 2; if d < bd then best, bd = g, d end end
	if not best then return 0, 0 end
	local d = math.max(1e-6, math.sqrt(bd))
	local x, y = (best.x - p.x) / d, (best.y - p.y) / d
	for _, h in ipairs(w.hunters) do
		local hx, hy = p.x - h.x, p.y - h.y
		local q = math.max(0.2, math.sqrt(hx * hx + hy * hy))
		if q < 3.5 then
			local k = (3.5 - q) / 3.5 * 2.6
			x, y = x + hx / q * k - hy / q * k * 0.5, y + hy / q * k + hx / q * k * 0.5   -- away and around
		end
	end
	local l = math.max(1, math.sqrt(x * x + y * y))
	return x / l, y / l
end
return M
