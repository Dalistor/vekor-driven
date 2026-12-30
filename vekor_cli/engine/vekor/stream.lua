-- Big worlds: which pieces to load around the player, and an origin that follows them.
local M = {}

-- Loads pieces within `load` and drops them only beyond `drop` (> load), so walking on a border does not reload anything.
-- At most `budget` pieces are loaded per call, the closest ones first.
function M.new(o)
	assert(o.drop > o.load, "drop must be larger than load")
	local S = { active = {}, count = 0 }
	function S.update(x, y)
		local size, added, removed, want = o.size, {}, {}, {}
		for k, c in pairs(S.active) do
			if ((c.i + 0.5) * size - x) ^ 2 + ((c.j + 0.5) * size - y) ^ 2 > o.drop ^ 2 then removed[#removed + 1] = c; S.active[k] = nil; S.count = S.count - 1 end
		end
		for i = math.floor((x - o.load) / size), math.floor((x + o.load) / size) do
			for j = math.floor((y - o.load) / size), math.floor((y + o.load) / size) do
				local d, k = ((i + 0.5) * size - x) ^ 2 + ((j + 0.5) * size - y) ^ 2, i .. "_" .. j
				if d <= o.load ^ 2 and not S.active[k] then want[#want + 1] = { i = i, j = j, key = k, d = d } end
			end
		end
		table.sort(want, function(a, b) if a.d ~= b.d then return a.d < b.d end return a.key < b.key end)
		for n = 1, math.min(#want, o.budget or 2) do local c = want[n]; S.active[c.key] = c; S.count = S.count + 1; added[n] = c end
		return added, removed
	end
	return S
end

-- Far from zero, positions lose precision and models shake. Returns the new origin when the player got too far from the current one.
function M.origin(x, y, ox, oy, limit, snap)
	if math.abs(x - ox) <= limit and math.abs(y - oy) <= limit then return ox, oy, false end
	return math.floor(x / snap + 0.5) * snap, math.floor(y / snap + 0.5) * snap, true
end
return M
