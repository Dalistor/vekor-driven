-- State machine with declared transitions: an unexpected change is an error, not a silent bug.
-- fsm.new("menu", { menu = { start = "play" }, play = { pause = "paused", die = "over" } })
local M = {}
function M.new(initial, states, on_change)
	assert(states[initial], "unknown state: " .. tostring(initial))
	local F = { current = initial, time = 0 }
	function F.can(event) return states[F.current][event] ~= nil end
	function F.send(event)
		local to = states[F.current][event]
		if not to then return false end
		assert(states[to], "unknown state: " .. to)
		local from = F.current
		F.current, F.time = to, 0
		if on_change then on_change(to, from, event) end
		return true
	end
	function F.update(dt) F.time = F.time + dt end
	return F
end
return M
