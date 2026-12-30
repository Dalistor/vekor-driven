-- A model as a picture: each column is a vertex and each row one part of it, so the engine's own image decoder loads it.
-- Rows: high byte of x, y, z + size of the step; low byte of x, y, z + fine part of the step; normal; color. 16 bytes per vertex.
-- /vekor/render/vertex.glsl does the opposite.
local M = {}
local floor, max, min, abs = math.floor, math.max, math.min, math.abs

-- mesh m -> four lists (tables or buffer streams) of bytes
function M.put(m, high, low, normal, color)
	local P, N, C, far = m.pos, m.nor, m.col, 1e-6
	for i = 1, #P do far = max(far, abs(P[i])) end
	local _, e = math.frexp(far / 32700)                                   -- far / 32700 = something in 0.5..1 * 2^e
	local fine = min(255, math.ceil((far / 32700 / 2 ^ (e - 1) - 1) * 256))
	local step, vertices = (1 + fine / 256) * 2 ^ (e - 1), #P / 3
	assert(e - 1 + 64 >= 0 and e - 1 + 64 <= 255, "the model is too big or too small")
	for i = 0, vertices - 1 do
		for k = 1, 3 do
			local v = floor(P[i * 3 + k] / step + 0.5) + 32768
			local h = floor(v / 256)
			high[i * 4 + k], low[i * 4 + k] = h, v - h * 256
			normal[i * 4 + k] = floor(N[i * 3 + k] * 127 + 0.5) + 128
		end
		high[i * 4 + 4], low[i * 4 + 4], normal[i * 4 + 4] = e - 1 + 64, fine, 0
	end
	for i = 1, #C do local v = C[i]; color[i] = v >= 1 and 255 or v <= 0 and 0 or floor(v * 255 + 0.5) end
	return vertices
end
return M
