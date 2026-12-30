-- Reads the compact text written by `vekor forge import`: numbers in 6 bit characters.
local M = {}
local ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
local VALUE = {}
for i = 1, 64 do VALUE[ABC:byte(i)] = i - 1 end

function M.reader(text)
	local at, byte = 1, string.byte
	local R = {}
	-- fixed width, most significant character first
	function R.fixed(chars) local v = 0; for _ = 1, chars do v = v * 64 + VALUE[byte(text, at)]; at = at + 1 end return v end
	-- variable width: 5 bits per character, the sixth says that there is more
	function R.var()
		local v, scale = 0, 1
		while true do
			local c = VALUE[byte(text, at)]; at = at + 1
			v = v + c % 32 * scale; scale = scale * 32
			if c < 32 then return v end
		end
	end
	function R.done() return at > #text end
	return R
end

function M.writer()
	local out, W = {}, {}
	local function put(v) out[#out + 1] = ABC:sub(v + 1, v + 1) end
	function W.fixed(v, chars) for i = chars - 1, 0, -1 do put(math.floor(v / 64 ^ i) % 64) end end
	function W.var(v) repeat local c = v % 32; v = math.floor(v / 32); put(c + (v > 0 and 32 or 0)) until v == 0 end
	function W.text() return table.concat(out) end
	return W
end

-- data { low, high, palette, vertices, faces, crease }: adds an imported model to mesh m.
-- Works on flat lists of numbers: a big model must not fill the memory with small tables.
function M.model(m, data)
	local r, X, Y, Z, low, high = M.reader(data.vertices), {}, {}, {}, data.low, data.high
	local sx, sy, sz, count = (high[1] - low[1]) / 4095, (high[2] - low[2]) / 4095, (high[3] - low[3]) / 4095, 0
	while not r.done() do
		count = count + 1
		X[count], Y[count], Z[count] = low[1] + sx * r.fixed(2), low[2] + sy * r.fixed(2), low[3] + sz * r.fixed(2)
	end
	-- faces: for each run of triangles with one color: color, count, then indices as distance to the next unused vertex
	local f, corner, color_of, top, n = M.reader(data.faces), {}, {}, 0, 0
	while not f.done() do
		local color, run = f.var(), f.var()
		for t = 1, run do
			color_of[n / 3 + 1] = color + 1
			for k = 1, 3 do
				local back = f.var()
				if back == 0 then top = top + 1; corner[n + k] = top else corner[n + k] = top + 1 - back end
			end
			n = n + 3
		end
	end
	-- normal of each face, not normalized: big faces weigh more
	local FX, FY, FZ, size = {}, {}, {}, {}
	-- corners that share a vertex, as linked lists: first[vertex] -> corner -> next_one[corner]
	local first, next_one = {}, {}
	for v = 1, count do first[v] = 0 end
	for i = 1, n, 3 do
		local a, b, c, t = corner[i], corner[i + 1], corner[i + 2], (i + 2) / 3
		local ux, uy, uz, vx, vy, vz = X[b] - X[a], Y[b] - Y[a], Z[b] - Z[a], X[c] - X[a], Y[c] - Y[a], Z[c] - Z[a]
		local x, y, z = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
		FX[t], FY[t], FZ[t], size[t] = x, y, z, math.max(math.sqrt(x * x + y * y + z * z), 1e-15)
		for k = 0, 2 do local v = corner[i + k]; next_one[i + k] = first[v]; first[v] = i + k end
	end
	-- smooth normals between faces that meet below the crease angle
	local limit, before = math.cos((data.crease or 40) * math.pi / 180), m.rgba
	local p, q = { {}, {}, {} }, { {}, {}, {} }
	local last
	for i = 1, n, 3 do
		local t = (i + 2) / 3
		local tx, ty, tz, ts = FX[t], FY[t], FZ[t], size[t]
		for k = 1, 3 do
			local v, x, y, z = corner[i + k - 1], 0, 0, 0
			local at = first[v]
			while at ~= 0 do
				local o = math.floor((at + 2) / 3)
				local ox, oy, oz = FX[o], FY[o], FZ[o]
				if (ox * tx + oy * ty + oz * tz) / (size[o] * ts) >= limit then x, y, z = x + ox, y + oy, z + oz end
				at = next_one[at]
			end
			p[k][1], p[k][2], p[k][3], q[k][1], q[k][2], q[k][3] = X[v], Y[v], Z[v], x, y, z
		end
		if color_of[t] ~= last then last = color_of[t]; m:color(data.palette[last]) end
		m:triangle(p[1], p[2], p[3], q[1], q[2], q[3])
	end
	m.rgba = before
	return m
end
return M
