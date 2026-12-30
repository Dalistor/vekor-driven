-- Game feel: camera shake and short freezes on impact. Pure Lua; the view applies the result.
local M = {}
function M.new()
	local F = { trauma = 0, freeze = 0, x = 0, y = 0, angle = 0, time = 0, scale = 1 }   -- scale: 0 turns the shake off (accessibility)
	function F.hit(strength, freeze) F.trauma = math.min(1, F.trauma + strength); F.freeze = math.max(F.freeze, freeze or 0) end
	-- returns true while the rules should wait
	function F.update(dt)
		F.time = F.time + dt
		F.trauma = math.max(0, F.trauma - dt * 1.6)
		local k, t = F.trauma * F.trauma * F.scale, F.time
		F.x = k * (math.sin(t * 61) + math.sin(t * 37.7)) * 0.5
		F.y = k * (math.sin(t * 53.3) + math.sin(t * 43.1)) * 0.5
		F.angle = k * math.sin(t * 47.9)
		if F.freeze > 0 then F.freeze = F.freeze - dt; return true end
		return false
	end
	return F
end
return M
