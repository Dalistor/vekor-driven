-- Keeps one game object for each thing of the rules: creates, moves and removes them. `place` turns arena x, y into a position.
local forge = require "vekor.forge"
local M = {}

function M.spawn(recipe, position, params)
	local id = factory.create("/view#object", position)
	forge.attach(msg.url(nil, id, "mesh"), recipe, params)
	return id
end

function M.new(recipe, place)
	local S, shown = {}, {}
	-- each(id, item, age) runs for every visible item
	function S.sync(items, dt, each)
		local seen = {}
		for _, item in ipairs(items) do
			local o = shown[item.id]
			if not o then o = { id = M.spawn(recipe, place(item.x, item.y)), age = 0 }; shown[item.id] = o end
			seen[item.id], o.age = true, o.age + dt
			go.set_position(place(item.x, item.y), o.id)
			each(o.id, item, o.age)
		end
		for k, o in pairs(shown) do if not seen[k] then go.delete(o.id); shown[k] = nil end end
	end
	function S.clear() for k, o in pairs(shown) do go.delete(o.id); shown[k] = nil end end
	return S
end

-- Small pieces thrown around a point; they shrink and disappear
function M.burst(recipe, params, position, n, spread)
	for i = 1, n do
		local a, r = 2 * math.pi * (i + math.random() * 0.6) / n, spread * (0.6 + math.random() * 0.6)
		local id = M.spawn(recipe, position, params)
		go.animate(id, "position", go.PLAYBACK_ONCE_FORWARD, position + M.around(a) * r, go.EASING_OUTCUBIC, 0.45)
		go.animate(id, "euler.z", go.PLAYBACK_ONCE_FORWARD, math.random(-400, 400), go.EASING_LINEAR, 0.45)
		go.animate(id, "scale", go.PLAYBACK_ONCE_FORWARD, 0.01, go.EASING_INCUBIC, 0.45, 0, function() go.delete(id) end)
	end
end
-- Direction of a piece; the 3D view replaces it to throw them on the ground plane
function M.around(a) return vmath.vector3(math.cos(a), math.sin(a), 0) end
return M
