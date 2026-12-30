-- Builds geometry from code. Pure Lua: runs in the game, in the tests and in the `vekor forge` tools.
-- Every shape is centered on its own origin; `at`, `rot` (degrees) and `scale` place it. Y is up, faces are counterclockwise.
-- Color alpha stores glow: 1 = lit surface, 0 = fully emissive.
local M = {}
local Mesh = {}
Mesh.__index = Mesh
local sin, cos, pi, sqrt, floor, max, min, abs = math.sin, math.cos, math.pi, math.sqrt, math.floor, math.max, math.min, math.abs

local IDENTITY = { 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0 }   -- 3x3 by rows, then the translation

-- detail: 1 = as designed, lower values build fewer triangles for slow machines
function M.new(detail)
	return setmetatable({ pos = {}, nor = {}, col = {}, detail = detail or 1, m = IDENTITY, stack = {}, rgba = { 1, 1, 1, 1 } }, Mesh)
end

function M.hex(value)
	local r, g, b = value:match("^#?(%x%x)(%x%x)(%x%x)$")
	assert(r, "color must look like #rrggbb: " .. tostring(value))
	return tonumber(r, 16) / 255, tonumber(g, 16) / 255, tonumber(b, 16) / 255
end

function Mesh:color(value, glow)
	local r, g, b = M.hex(value)
	self.rgba = { r, g, b, 1 - (glow or 0) }
	return self
end

-- ---- transforms
local function compose(a, t)
	local at, rot, s = t.at or { 0, 0, 0 }, t.rot or { 0, 0, 0 }, t.scale or 1
	if type(s) == "number" then s = { s, s, s } end
	local x, y, z = rot[1] * pi / 180, rot[2] * pi / 180, rot[3] * pi / 180
	local cx, sx, cy, sy, cz, sz = cos(x), sin(x), cos(y), sin(y), cos(z), sin(z)
	-- Y * X * Z
	local b = {
		(cy * cz + sy * sx * sz) * s[1], (-cy * sz + sy * sx * cz) * s[2], sy * cx * s[3],
		cx * sz * s[1], cx * cz * s[2], -sx * s[3],
		(-sy * cz + cy * sx * sz) * s[1], (sy * sz + cy * sx * cz) * s[2], cy * cx * s[3],
	}
	local o = {}
	for i = 0, 2 do
		for j = 1, 3 do o[i * 3 + j] = a[i * 3 + 1] * b[j] + a[i * 3 + 2] * b[3 + j] + a[i * 3 + 3] * b[6 + j] end
		o[10 + i] = a[i * 3 + 1] * at[1] + a[i * 3 + 2] * at[2] + a[i * 3 + 3] * at[3] + a[10 + i]
	end
	return o
end

-- Everything built inside fn is placed by t: m:group({ at = { 0, 1, 0 } }, function() ... end)
function Mesh:group(t, fn)
	local before = self.m
	self.m = compose(before, t)
	fn(self)
	self.m = before
	return self
end

-- n copies turned around the Y axis (or another axis: "x", "z")
function Mesh:around(n, fn, axis)
	for i = 0, n - 1 do
		local a = 360 * i / n
		self:group({ rot = axis == "x" and { a, 0, 0 } or axis == "z" and { 0, 0, a } or { 0, a, 0 } }, function() fn(self, i + 1) end)
	end
	return self
end

-- Repeats fn mirrored on X: both sides of a character or vehicle
function Mesh:both_sides(fn)
	fn(self, 1)
	return self:group({ scale = { -1, 1, 1 } }, function() fn(self, -1) end)
end

function Mesh:sides(n) return max(3, floor(n * self.detail + 0.5)) end

-- ---- triangles
local function normal_of(a, b, c)
	local ux, uy, uz, vx, vy, vz = b[1] - a[1], b[2] - a[2], b[3] - a[3], c[1] - a[1], c[2] - a[2], c[3] - a[3]
	local x, y, z = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
	local l = sqrt(x * x + y * y + z * z)
	if l < 1e-12 then return nil end
	return { x / l, y / l, z / l }
end

-- The cofactor matrix keeps normals right under uneven scale. Made once for each placement
local function normal_matrix(m)
	local n = m.normals
	if not n then
		n = { m[5] * m[9] - m[6] * m[8], m[6] * m[7] - m[4] * m[9], m[4] * m[8] - m[5] * m[7], m[3] * m[8] - m[2] * m[9], m[1] * m[9] - m[3] * m[7], m[2] * m[7] - m[1] * m[8], m[2] * m[6] - m[3] * m[5], m[3] * m[4] - m[1] * m[6], m[1] * m[5] - m[2] * m[4] }
		n.sign = m[1] * n[1] + m[2] * n[2] + m[3] * n[3] < 0 and -1 or 1
		m.normals = n
	end
	return n
end

function Mesh:triangle(a, b, c, na, nb, nc)
	if not (na and nb and nc) then
		local flat = normal_of(a, b, c)
		if not flat then return self end                               -- zero area
		na, nb, nc = na or flat, nb or flat, nc or flat
	elseif not normal_of(a, b, c) then return self end
	local m = self.m
	local n = normal_matrix(m)
	local sign = n.sign
	if sign < 0 then b, c, nb, nc = c, b, nc, nb end                   -- mirrored: keeps the front face outside
	local P, N, C, col = self.pos, self.nor, self.col, self.rgba
	local k, q = #P, #C
	for i = 1, 3 do
		local p, v = a, na
		if i == 2 then p, v = b, nb elseif i == 3 then p, v = c, nc end
		local px, py, pz, vx, vy, vz = p[1], p[2], p[3], v[1], v[2], v[3]
		P[k + 1] = m[1] * px + m[2] * py + m[3] * pz + m[10]
		P[k + 2] = m[4] * px + m[5] * py + m[6] * pz + m[11]
		P[k + 3] = m[7] * px + m[8] * py + m[9] * pz + m[12]
		local x, y, z = (n[1] * vx + n[2] * vy + n[3] * vz) * sign, (n[4] * vx + n[5] * vy + n[6] * vz) * sign, (n[7] * vx + n[8] * vy + n[9] * vz) * sign
		local l = sqrt(x * x + y * y + z * z); if l < 1e-20 then l = 1 end
		N[k + 1], N[k + 2], N[k + 3] = x / l, y / l, z / l
		C[q + 1], C[q + 2], C[q + 3], C[q + 4] = col[1], col[2], col[3], col[4]
		k, q = k + 3, q + 4
	end
	return self
end

-- Convex flat polygon, points counterclockwise
function Mesh:face(points)
	for i = 2, #points - 1 do self:triangle(points[1], points[i], points[i + 1]) end
	return self
end

-- Runs fn inside the placement of the options table, when it has one
local function placed(self, o, fn)
	if o.color then local before = self.rgba; self:color(o.color, o.glow); local r = placed(self, { at = o.at, rot = o.rot, scale = o.scale }, fn); self.rgba = before; return r end
	if o.at or o.rot or o.scale then return self:group(o, fn) end
	fn(self)
	return self
end

-- ---- solids
-- size { x, y, z }, bevel: chamfer width (dropped on low detail)
function Mesh:box(o)
	local s, b = o.size or { 1, 1, 1 }, o.bevel or 0
	local h = { s[1] / 2, s[2] / 2, s[3] / 2 }
	b = self.detail < 0.6 and 0 or min(b, h[1] * 0.98, h[2] * 0.98, h[3] * 0.98)
	return placed(self, o, function()
		local function outward(points)
			local n = normal_of(points[1], points[2], points[3])
			if not n then return end
			local x, y, z = 0, 0, 0
			for _, p in ipairs(points) do x, y, z = x + p[1], y + p[2], z + p[3] end
			if n[1] * x + n[2] * y + n[3] * z < 0 then
				local r = {}
				for i = #points, 1, -1 do r[#r + 1] = points[i] end
				points = r
			end
			self:face(points)
		end
		-- corner of the face on `axis`, with signs s
		local function corner(sg, axis)
			local p = {}
			for i = 1, 3 do p[i] = sg[i] * (i == axis and h[i] or h[i] - b) end
			return p
		end
		for axis = 1, 3 do
			local u, v = axis % 3 + 1, (axis + 1) % 3 + 1
			for _, d in ipairs({ 1, -1 }) do
				local points = {}
				for i, uv in ipairs({ { 1, 1 }, { -1, 1 }, { -1, -1 }, { 1, -1 } }) do
					local sg = {}; sg[axis], sg[u], sg[v] = d, uv[1], uv[2]
					points[i] = corner(sg, axis)
				end
				outward(points)
			end
			if b > 0 then
				for _, su in ipairs({ 1, -1 }) do for _, sv in ipairs({ 1, -1 }) do
					local p, q = {}, {}
					p[axis], p[u], p[v] = 1, su, sv; q[axis], q[u], q[v] = -1, su, sv
					outward({ corner(p, u), corner(p, v), corner(q, v), corner(q, u) })
				end end
			end
		end
		if b > 0 then
			for i = 0, 7 do
				local sg = { i % 2 * 2 - 1, floor(i / 2) % 2 * 2 - 1, floor(i / 4) * 2 - 1 }
				outward({ corner(sg, 1), corner(sg, 2), corner(sg, 3) })
			end
		end
	end)
end

-- Turns a profile { { radius, y }, ... } (bottom to top) around Y. smooth = rounded along the profile too
function Mesh:lathe(o)
	local prof, n = o.profile, self:sides(o.sides or 16)
	return placed(self, o, function()
		local seg = {}
		for i = 1, #prof - 1 do
			local dr, dy = prof[i + 1][1] - prof[i][1], prof[i + 1][2] - prof[i][2]
			local l = sqrt(dr * dr + dy * dy); if l < 1e-9 then l = 1 end
			seg[i] = { dy / l, -dr / l }
		end
		local function normal(i, k)                                       -- point k of segment i
			if not o.smooth then return seg[i] end
			local a, b = seg[k - 1] or seg[k], seg[k] or seg[k - 1]
			local r, y = a[1] + b[1], a[2] + b[2]
			if prof[k][1] < 1e-6 then r = 0 end
			local l = sqrt(r * r + y * y); if l < 1e-9 then return seg[i] end
			return { r / l, y / l }
		end
		for i = 1, #prof - 1 do
			local n1, n2, p1, p2 = normal(i, i), normal(i, i + 1), prof[i], prof[i + 1]
			for k = 0, n - 1 do
				local a, b = 2 * pi * k / n, 2 * pi * (k + 1) / n
				local ca, sa, cb, sb = cos(a), -sin(a), cos(b), -sin(b)
				local A, B = { p1[1] * ca, p1[2], p1[1] * sa }, { p1[1] * cb, p1[2], p1[1] * sb }
				local C, D = { p2[1] * cb, p2[2], p2[1] * sb }, { p2[1] * ca, p2[2], p2[1] * sa }
				local na, nb = { n1[1] * ca, n1[2], n1[1] * sa }, { n1[1] * cb, n1[2], n1[1] * sb }
				local nc, nd = { n2[1] * cb, n2[2], n2[1] * sb }, { n2[1] * ca, n2[2], n2[1] * sa }
				if o.faceted then na, nb, nc, nd = nil, nil, nil, nil end
				self:triangle(A, B, C, na, nb, nc); self:triangle(A, C, D, na, nc, nd)
			end
		end
	end)
end

-- r (bottom), r2 (top, 0 = cone), h, sides, open = without the caps
function Mesh:cylinder(o)
	local r, h = o.r or 0.5, (o.h or 1) / 2
	local r2 = o.r2 or r
	local p = o.open and { { r, -h }, { r2, h } } or { { 0, -h }, { r, -h }, { r2, h }, { 0, h } }
	return self:lathe({ profile = p, sides = o.sides, at = o.at, rot = o.rot, scale = o.scale, color = o.color, glow = o.glow, faceted = o.faceted })
end

function Mesh:sphere(o)
	local r, rings, p = o.r or 0.5, max(3, floor((o.rings or 10) * self.detail + 0.5)), {}
	for i = 0, rings do local a = pi * i / rings; p[i + 1] = { i % rings == 0 and 0 or r * sin(a), -r * cos(a) } end
	return self:lathe({ profile = p, smooth = not o.faceted, sides = o.sides or 18, at = o.at, rot = o.rot, scale = o.scale, color = o.color, glow = o.glow, faceted = o.faceted })
end

-- Cylinder with round ends; h is the total height
function Mesh:capsule(o)
	local r, half, n, p = o.r or 0.25, 0, max(2, floor((o.rings or 5) * self.detail + 0.5)), {}
	half = max(0, (o.h or 1) / 2 - r)
	for i = 0, n do local a = pi / 2 * i / n; p[#p + 1] = { i == 0 and 0 or r * sin(a), -half - r * cos(a) } end
	for i = 0, n do local a = pi / 2 * i / n; p[#p + 1] = { i == n and 0 or r * cos(a), half + r * sin(a) } end
	return self:lathe({ profile = p, smooth = true, sides = o.sides or 16, at = o.at, rot = o.rot, scale = o.scale, color = o.color, glow = o.glow })
end

function Mesh:torus(o)
	local R, r, n, k = o.r or 0.5, o.tube or 0.15, self:sides(o.sides or 24), self:sides(o.tube_sides or 10)
	return placed(self, o, function()
		local function at(i, j)
			local a, b = 2 * pi * i / n, 2 * pi * j / k
			local x, y = cos(b), sin(b)
			return { (R + r * x) * cos(a), r * y, -(R + r * x) * sin(a) }, { x * cos(a), y, -x * sin(a) }
		end
		for i = 0, n - 1 do for j = 0, k - 1 do
			local a, na = at(i, j); local b, nb = at(i + 1, j); local c, nc = at(i + 1, j + 1); local d, nd = at(i, j + 1)
			self:triangle(a, b, c, na, nb, nc); self:triangle(a, c, d, na, nc, nd)
		end end
	end)
end

-- ---- outlines (lists of { x, y }, counterclockwise) for flat shapes and extrusions
function M.circle(r, n, sx, sy) local o = {}; for i = 0, (n or 24) - 1 do local a = 2 * pi * i / (n or 24); o[i + 1] = { r * cos(a) * (sx or 1), r * sin(a) * (sy or 1) } end return o end
function M.star(points, r, inner) local o = {}; for i = 0, points * 2 - 1 do local a, q = pi / 2 + pi * i / points, i % 2 == 0 and r or inner; o[i + 1] = { q * cos(a), q * sin(a) } end return o end
function M.rect(w, h, r, n)
	if not r or r <= 0 then return { { -w / 2, -h / 2 }, { w / 2, -h / 2 }, { w / 2, h / 2 }, { -w / 2, h / 2 } } end
	local o = {}; n = n or 4
	for q, c in ipairs({ { 1, 1 }, { -1, 1 }, { -1, -1 }, { 1, -1 } }) do
		for i = 0, n do local a = (q - 1 + i / n) * pi / 2; o[#o + 1] = { c[1] * (w / 2 - r) + r * cos(a), c[2] * (h / 2 - r) + r * sin(a) } end
	end
	return o
end

local function cross(a, b, c) return (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]) end

-- Ear clipping; accepts concave outlines in either direction
function M.triangulate(outline)
	local area, list, out = 0, {}, {}
	for i, p in ipairs(outline) do local q = outline[i % #outline + 1]; area = area + p[1] * q[2] - q[1] * p[2] end
	for i = 1, #outline do list[i] = area >= 0 and outline[i] or outline[#outline + 1 - i] end
	local ring = {}
	for i, p in ipairs(list) do ring[i] = p end
	local guard = #list * #list + 10
	while #list > 3 and guard > 0 do
		local clipped = false
		for i = 1, #list do
			guard = guard - 1
			local a, b, c = list[(i - 2) % #list + 1], list[i], list[i % #list + 1]
			if cross(a, b, c) > 1e-12 then
				local clear = true
				for _, p in ipairs(list) do
					if p ~= a and p ~= b and p ~= c and cross(a, b, p) >= 0 and cross(b, c, p) >= 0 and cross(c, a, p) >= 0 then clear = false break end
				end
				if clear then out[#out + 1] = { a, b, c }; table.remove(list, i); clipped = true break end
			end
		end
		if not clipped then table.remove(list, 1) end                    -- repeated or aligned points
	end
	if #list == 3 then out[#out + 1] = { list[1], list[2], list[3] } end
	return out, ring
end

-- Flat outline facing +Z. z orders the layers of 2D drawings
function Mesh:shape(o)
	return placed(self, o, function()
		local z = o.z or 0
		for _, t in ipairs((M.triangulate(o.outline))) do self:triangle({ t[1][1], t[1][2], z }, { t[2][1], t[2][2], z }, { t[3][1], t[3][2], z }) end
	end)
end

-- Outline with thickness along Z
function Mesh:extrude(o)
	local d = (o.depth or 1) / 2
	return placed(self, o, function()
		local tris, ring = M.triangulate(o.outline)
		for _, t in ipairs(tris) do
			local a, b, c = t[1], t[2], t[3]
			self:triangle({ a[1], a[2], d }, { b[1], b[2], d }, { c[1], c[2], d })
			self:triangle({ a[1], a[2], -d }, { c[1], c[2], -d }, { b[1], b[2], -d })
		end
		for i, p in ipairs(ring) do
			local q = ring[i % #ring + 1]
			self:face({ { p[1], p[2], -d }, { q[1], q[2], -d }, { q[1], q[2], d }, { p[1], p[2], d } })
		end
	end)
end

-- ---- finishing
local function flatten_normals(self)
	local P, N = self.pos, self.nor
	for i = 1, #P, 9 do
		local n = normal_of({ P[i], P[i + 1], P[i + 2] }, { P[i + 3], P[i + 4], P[i + 5] }, { P[i + 6], P[i + 7], P[i + 8] }) or { 0, 1, 0 }
		for k = 0, 6, 3 do N[i + k], N[i + k + 1], N[i + k + 2] = n[1], n[2], n[3] end
	end
end

-- Moves the points at random (rocks, trees, terrain). Points in the same place move together, so no gaps open
function Mesh:rough(amount, rng)
	local moved, P = {}, self.pos
	for i = 1, #P, 3 do
		local key = floor(P[i] * 1000 + 0.5) .. "," .. floor(P[i + 1] * 1000 + 0.5) .. "," .. floor(P[i + 2] * 1000 + 0.5)
		local d = moved[key]
		if not d then d = { (rng:next() - 0.5) * 2 * amount, (rng:next() - 0.5) * 2 * amount, (rng:next() - 0.5) * 2 * amount }; moved[key] = d end
		P[i], P[i + 1], P[i + 2] = P[i] + d[1], P[i + 1] + d[2], P[i + 2] + d[3]
	end
	flatten_normals(self)
	return self
end

-- fn(x, y, z, nx, ny, nz, r, g, b) returns a new r, g, b: gradients, dirt, painted light
function Mesh:paint(fn)
	local P, N, C = self.pos, self.nor, self.col
	for i = 0, #P / 3 - 1 do
		C[i * 4 + 1], C[i * 4 + 2], C[i * 4 + 3] = fn(P[i * 3 + 1], P[i * 3 + 2], P[i * 3 + 3], N[i * 3 + 1], N[i * 3 + 2], N[i * 3 + 3], C[i * 4 + 1], C[i * 4 + 2], C[i * 4 + 3])
	end
	return self
end

-- Darkens the base of the object: cheap contact shadow
function Mesh:ground_shade(strength)
	local b = self:bounds()
	local h = max(b[5] - b[2], 1e-6)
	return self:paint(function(_, y, _, _, _, _, r, g, bl) local k = 1 - (strength or 0.35) * (1 - (y - b[2]) / h) ^ 2; return r * k, g * k, bl * k end)
end

function Mesh:triangles() return #self.pos / 9 end
function Mesh:bounds()
	local b, P = { 1e9, 1e9, 1e9, -1e9, -1e9, -1e9 }, self.pos
	for i = 1, #P, 3 do for k = 0, 2 do b[k + 1] = min(b[k + 1], P[i + k]); b[k + 4] = max(b[k + 4], P[i + k]) end end
	return b
end
return M
