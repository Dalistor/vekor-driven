-- Fixed time step: the rules always advance in equal steps, whatever the frame rate.
local M = {}

-- step(dt) runs the rules. max_steps limits the catch-up after a freeze
function M.new(step, hz, max_steps)
	local L = { dt = 1 / (hz or 60), left = 0, alpha = 0 }
	-- returns alpha (0..1), how far the drawing is between the previous step and the last one
	function L.advance(dt)
		L.left = math.min(L.left + dt, L.dt * (max_steps or 5))
		while L.left >= L.dt - 1e-9 do L.left = L.left - L.dt; step(L.dt) end
		L.alpha = math.max(0, L.left / L.dt)
		return L.alpha
	end
	-- exact number of steps, used by automatic play
	function L.run(count) for _ = 1, count do step(L.dt) end; L.alpha = 1; return 1 end
	return L
end
return M
