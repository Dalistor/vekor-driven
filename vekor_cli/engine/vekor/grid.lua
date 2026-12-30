-- Finds things by area without testing every pair. Items need x and y; rebuild it every step or when they move.
local M = {}
local floor = math.floor
function M.new(cell)
	local G, cells = {}, {}
	local function key(i, j) return i * 73856093 + j end
	function G.clear() cells = {} end
	function G.add(item)
		local k = key(floor(item.x / cell), floor(item.y / cell))
		local list = cells[k]
		if list then list[#list + 1] = item else cells[k] = { item } end
	end
	-- calls fn(item, squared distance) for every item within r
	function G.near(x, y, r, fn)
		for i = floor((x - r) / cell), floor((x + r) / cell) do
			for j = floor((y - r) / cell), floor((y + r) / cell) do
				for _, item in ipairs(cells[key(i, j)] or {}) do
					local d = (item.x - x) ^ 2 + (item.y - y) ^ 2
					if d <= r * r then fn(item, d) end
				end
			end
		end
	end
	return G
end
return M
