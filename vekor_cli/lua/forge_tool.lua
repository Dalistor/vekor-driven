-- Tools for recipes outside the game: numbers, pictures, and files. Called by vekor_cli/forge.py.
local recipe = require "vekor.forge.recipe"
local synth = require "vekor.forge.synth"
local pack = require "vekor.forge.pack"
local picture = require "vekor.forge.picture"
local rng = require "vekor.rng"
local sin, cos, pi, floor, sqrt, max, min = math.sin, math.cos, math.pi, math.floor, math.sqrt, math.max, math.min
local T = {}

local function write(path, bytes) local f = assert(io.open(path, "wb")); f:write(bytes); f:close() end
local function parameters(list)
	local p
	for _, text in ipairs(list) do local k, v = text:match("^([%w_]+)=(.*)$"); assert(k, "use name=value: " .. text); p = p or {}; p[k] = tonumber(v) or v end
	return p
end
local function image(w, h, r, g, b) local img = { w = w, h = h }; for i = 0, w * h - 1 do img[i * 3 + 1], img[i * 3 + 2], img[i * 3 + 3] = r, g, b end return img end
local function save(img, path)
	local rows = {}
	for y = 0, img.h - 1 do
		local row = {}
		for x = 1, img.w * 3 do row[x] = string.char(max(0, min(255, floor(img[y * img.w * 3 + x] * 255 + 0.5)))) end
		rows[#rows + 1] = table.concat(row)
	end
	write(path, ("P6 %d %d 255\n"):format(img.w, img.h) .. table.concat(rows))
end

-- ---- models
local function draw(img, m, ox, oy, size, yaw, pitch)
	local P, N, C, b = m.pos, m.nor, m.col, m:bounds()
	local cx, cy, cz = (b[1] + b[4]) / 2, (b[2] + b[5]) / 2, (b[3] + b[6]) / 2
	local radius = sqrt((b[4] - b[1]) ^ 2 + (b[5] - b[2]) ^ 2 + (b[6] - b[3]) ^ 2) / 2
	local k, depth = size * 0.47 / max(radius, 1e-6), {}
	local ca, sa, cp, sp = cos(yaw), sin(yaw), cos(pitch), sin(pitch)
	local function turn(x, y, z) local u, w = x * ca - z * sa, x * sa + z * ca; return u, y * cp - w * sp, y * sp + w * cp end
	for t = 0, #P / 9 - 1 do
		local v = {}
		for i = 0, 2 do
			local q = t * 9 + i * 3
			local x, y, z = turn(P[q + 1] - cx, P[q + 2] - cy, P[q + 3] - cz)
			local nx, ny, nz = turn(N[q + 1], N[q + 2], N[q + 3])
			v[i + 1] = { size / 2 + x * k, size / 2 - y * k, z, nx, ny, nz }
		end
		local A, B, D = v[1], v[2], v[3]
		local area = (B[1] - A[1]) * (D[2] - A[2]) - (B[2] - A[2]) * (D[1] - A[1])
		if area < -1e-9 then                                              -- back faces stay out, as in the game: wrong winding shows as holes
			local q = t * 12
			local r, g, bl, glow = C[q + 1], C[q + 2], C[q + 3], 1 - C[q + 4]
			for y = max(0, floor(min(A[2], B[2], D[2]))), min(size - 1, floor(max(A[2], B[2], D[2])) + 1) do
				for x = max(0, floor(min(A[1], B[1], D[1]))), min(size - 1, floor(max(A[1], B[1], D[1])) + 1) do
					local px, py = x + 0.5, y + 0.5
					local w1 = ((B[1] - px) * (D[2] - py) - (B[2] - py) * (D[1] - px)) / area
					local w2 = ((D[1] - px) * (A[2] - py) - (D[2] - py) * (A[1] - px)) / area
					local w3 = 1 - w1 - w2
					if w1 >= 0 and w2 >= 0 and w3 >= 0 then
						local z, at = w1 * A[3] + w2 * B[3] + w3 * D[3], y * size + x
						if not depth[at] or z > depth[at] then
							depth[at] = z
							local nx, ny, nz = w1 * A[4] + w2 * B[4] + w3 * D[4], w1 * A[5] + w2 * B[5] + w3 * D[5], w1 * A[6] + w2 * B[6] + w3 * D[6]
							local l = max(1e-6, sqrt(nx * nx + ny * ny + nz * nz))
							local light = 0.42 + 0.18 * ny / l + 0.62 * max(0, (nx * -0.45 + ny * 0.65 + nz * 0.61) / l)
							light = light + (1.15 - light) * glow
							local o = ((oy + y) * img.w + ox + x) * 3
							img[o + 1], img[o + 2], img[o + 3] = r * light, g * light, bl * light
						end
					end
				end
			end
		end
	end
end

local function model_picture(m, path)
	local size = 400
	if m.flat then
		local img = image(size, size, 0.16, 0.17, 0.22); draw(img, m, 0, 0, size, 0, 0); save(img, path); return "front"
	end
	local img = image(size * 2, size * 2, 0.16, 0.17, 0.22)
	draw(img, m, 0, 0, size, 0.6, 0.45); draw(img, m, size, 0, size, 0, 0); draw(img, m, 0, size, size, pi / 2, 0); draw(img, m, size, size, size, 0, pi / 2)
	for i = 0, size * 2 - 1 do for _, o in ipairs({ (size * size * 2 + i) * 3, (i * size * 2 + size) * 3 }) do img[o + 1], img[o + 2], img[o + 3] = 0.3, 0.31, 0.38 end end
	save(img, path)
	return "three-quarter | front (+Z) / right side (+X) | top"
end

-- ---- sound
local function fft(re, im)
	local n, j = #re, 1
	for i = 1, n do
		if j > i then re[i], re[j], im[i], im[j] = re[j], re[i], im[j], im[i] end
		local m = n / 2
		while m >= 2 and j > m do j = j - m; m = m / 2 end
		j = j + m
	end
	local half = 1
	while half < n do
		for m = 1, half do
			local a = -pi * (m - 1) / half
			local wr, wi = cos(a), sin(a)
			for i = m, n, half * 2 do
				local k = i + half
				local tr, ti = wr * re[k] - wi * im[k], wr * im[k] + wi * re[k]
				re[k], im[k] = re[i] - tr, im[i] - ti; re[i], im[i] = re[i] + tr, im[i] + ti
			end
		end
		half = half * 2
	end
end

-- windowed spectrum of the frame that starts at sample `from` (may be outside the sound)
local function spectrum(s, from, size, padded)
	local re, im = {}, {}
	for i = 0, padded - 1 do re[i + 1], im[i + 1] = i < size and (s[from + i + 1] or 0) * (0.5 - 0.5 * cos(2 * pi * i / size)) or 0, 0 end
	fft(re, im)
	return re, im
end

local function sound_picture(s, path)
	local w, h, wave = 900, 420, 130
	local img = image(w, h, 0.10, 0.11, 0.15)
	for x = 0, w - 1 do
		local lo, hi = 0, 0
		for i = floor(x * s.n / w) + 1, floor((x + 1) * s.n / w) do local v = s[i] or 0; lo, hi = min(lo, v), max(hi, v) end
		for y = floor(wave / 2 * (1 - min(1, hi))), floor(wave / 2 * (1 - max(-1, lo))) do local o = (min(wave - 1, y) * w + x) * 3; img[o + 1], img[o + 2], img[o + 3] = 1, 0.82, 0.4 end
	end
	local size, bins = 1024, h - wave - 10
	for x = 0, w - 1, 3 do
		local re, im = spectrum(s, floor(x / w * s.n) - size / 2, size, size)
		for y = 0, bins - 1 do
			local f = 40 * (s.rate / 2 / 40) ^ (1 - y / bins)
			local i = min(size / 2, floor(f / s.rate * size + 0.5) + 1)
			local v = max(0, min(1, (20 * math.log10(sqrt(re[i] ^ 2 + im[i] ^ 2) * 4 / size + 1e-9) + 78) / 78))
			for d = 0, 2 do if x + d < w then local o = ((wave + 10 + y) * w + x + d) * 3; img[o + 1], img[o + 2], img[o + 3] = v * 1.1, v * v * 0.9, 0.18 + v * 0.35 * (1 - v) end end
		end
	end
	save(img, path)
end

local function sound_numbers(s)
	local sum, clipped, jump = 0, 0, 0
	for i = 1, s.n do sum = sum + s[i] ^ 2; if math.abs(s[i]) > 1 then clipped = clipped + 1 end end
	jump = math.abs(s[1]) + math.abs(s[s.n])
	return ("peak=%.3f\trms=%.3f\tclipped=%d\tedges=%.3f"):format(s:peak(), sqrt(sum / s.n), clipped, jump)
end

-- ---- commands
function T.info(name, detail, ...)
	local r = require(name)
	local from = os.clock()
	if r.kind == "model" then
		local m = recipe.model(r, parameters({ ... }), tonumber(detail))
		local b = m:bounds()
		print(("model\tms=%.2f\ttriangles=%d\tsize=%.2f x %.2f x %.2f\tbase=%.2f\tmemory=%d"):format((os.clock() - from) * 1000, m:triangles(), b[4] - b[1], b[5] - b[2], b[6] - b[3], b[2], #m.pos / 3 * 16))
	else
		local s = recipe.sound(r, parameters({ ... })); local wav = s:wav()
		print(("sound\tms=%.2f\tseconds=%.2f\trate=%d\t%s\tloop=%s\tmemory=%d"):format((os.clock() - from) * 1000, s.n / s.rate, s.rate, sound_numbers(s), tostring(r.loop or false), #wav))
	end
end
function T.preview(name, detail, path, ...)
	local r = require(name)
	if r.kind == "model" then
		local m = recipe.model(r, parameters({ ... }), tonumber(detail))
		local flat = true
		for i = 3, #m.nor, 3 do if m.nor[i] < 0.999 then flat = false break end end
		m.flat = flat
		print("views\t" .. model_picture(m, path))
	else sound_picture(recipe.sound(r, parameters({ ... })), path); print("views\twaveform / spectrogram (40 Hz at the bottom)") end
end
function T.export(name, detail, path, ...)
	local r = require(name)
	if r.kind == "sound" then write(path, recipe.sound(r, parameters({ ... })):wav()) return end
	local m = recipe.model(r, parameters({ ... }), tonumber(detail))
	local out = {}
	for i = 1, #m.pos / 3 do
		local a, c = (i - 1) * 3, (i - 1) * 4
		out[i] = ("%.6f %.6f %.6f %.5f %.5f %.5f %.4f %.4f %.4f"):format(m.pos[a + 1], m.pos[a + 2], m.pos[a + 3], m.nor[a + 1], m.nor[a + 2], m.nor[a + 3], m.col[c + 1], m.col[c + 2], m.col[c + 3])
	end
	write(path, table.concat(out, "\n"))
end
-- Ready files for the game: raw picture rows or .wav in `folder`, and the text of recipes/index.lua in the output
function T.bake(folder, ...)
	local lines = { "-- Written by `vekor build` from the files in this folder. Do not edit.", "return {" }
	for _, module in ipairs({ ... }) do
		local r, name = require(module), module:match("[%w_]+$")
		assert(r.kind == "model" or r.kind == "sound", module .. ": kind must be \"model\" or \"sound\"")
		local params, ready, seen = {}, {}, {}
		for k, v in pairs(r.params or {}) do params[#params + 1] = ("[%q] = %s"):format(k, type(v) == "string" and ("%q"):format(v) or tostring(v)) end
		table.sort(params)
		for i, version in ipairs({ {}, unpack(r.variants or {}) }) do
			local key = recipe.key(name, r, version)
			if not seen[key] then
				seen[key] = true
				local file = name .. (i > 1 and "-" .. i or "")
				if r.kind == "model" then
					local m = recipe.model(r, version, 1)
					local rows, text = { {}, {}, {}, {} }, {}
					local vertices = picture.put(m, rows[1], rows[2], rows[3], rows[4])
					for _, row in ipairs(rows) do for at = 1, #row, 4096 do text[#text + 1] = string.char(unpack(row, at, min(at + 4095, #row))) end end
					write(("%s/%s.%d.raw"):format(folder, file, vertices), table.concat(text))
					ready[#ready + 1] = ("[%q] = { file = \"/forged/%s.png\", bounds = { %s } }"):format(key, file, (("%.5g "):rep(6):format(unpack(m:bounds())):gsub(" $", ""):gsub(" ", ", ")))
				else
					write(("%s/%s.wav"):format(folder, file), recipe.sound(r, version):wav())
					ready[#ready + 1] = ("[%q] = { file = \"/forged/%s.wav\" }"):format(key, file)
				end
			end
		end
		lines[#lines + 1] = ("\t[%q] = { params = { %s }, load = function() return require %q end, ready = { %s } },"):format(name, table.concat(params, ", "), module, table.concat(ready, ", "))
	end
	lines[#lines + 1] = "}\n"
	io.write(table.concat(lines, "\n"))
end

local command = table.remove(arg, 1)
assert(T[command], "unknown command")(unpack(arg))
