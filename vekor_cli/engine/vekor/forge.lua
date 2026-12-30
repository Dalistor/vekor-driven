-- Puts the recipes in the game. `vekor build` leaves the default version and the `variants` of each recipe ready in /forged:
-- those are only loaded. Any other version is built here, on the spot. Everything is made once and shared.
-- forge.start(require "recipes.index") then forge.attach("#mesh", "gem") and forge.sound("#coin", "coin")
local recipe = require "vekor.forge.recipe"
local picture = require "vekor.forge.picture"
local M = { detail = 1, stats = {}, bytes = 0 }          -- bytes: size of everything loaded now
local recipes, cache, count = {}, {}, 0
local floor_kb, loose = collectgarbage("count"), 0
local BYTES = { "position", "position_low", "normal", "color" }
local STREAMS = {}
for i, name in ipairs(BYTES) do BYTES[i] = hash(name); STREAMS[i] = { name = BYTES[i], type = buffer.VALUE_TYPE_UINT8, count = 4 } end
local PIXELS, AABB = hash("data"), hash("AABB")

-- index: name -> { params, load = function() return recipe end, ready = { [key] = { file, bounds } } }
function M.start(index) recipes = index end

local function get(name, params, make, open)
	local r = assert(recipes[name], "unknown recipe: " .. tostring(name))
	local key = recipe.key(name, r, params)
	local id = key .. M.detail
	if not cache[id] then
		local from, ready = socket.gettime(), M.detail == 1 and r.ready[key]
		count = count + 1
		local path, size = (ready and open or make)(ready or r.load(), "/vekor_forge/" .. count)
		cache[id] = { path = path, bytes = size }
		M.bytes = M.bytes + size
		-- Lua does not see the size of the pictures it already used: without this they pile up in the memory
		loose = loose + size
		if loose > 3e6 or collectgarbage("count") - floor_kb > 12000 then collectgarbage(); loose, floor_kb = 0, collectgarbage("count") end
		M.stats[#M.stats + 1] = { name = key, ready = ready and true or false, ms = (socket.gettime() - from) * 1000, bytes = size }
	end
	return cache[id].path
end

-- Gives the memory back. The file stays on the disk and is read again when needed. An object that still shows the item keeps it
-- alive until it is deleted, so this is safe right after go.delete.
function M.unload(name, params)
	local id = recipe.key(name, assert(recipes[name], "unknown recipe: " .. tostring(name)), params) .. M.detail
	local item = cache[id]
	if not item then return false end
	cache[id] = nil
	M.bytes = M.bytes - item.bytes
	resource.release(item.path)
	return true
end

local function finish_model(b, bounds, path, vertices)
	buffer.set_metadata(b, AABB, bounds, buffer.VALUE_TYPE_FLOAT32)   -- lets the engine skip what is off screen
	return resource.create_buffer(path .. ".bufferc", { buffer = b }), vertices * 16
end

local function open_model(ready, path)
	local img = assert(image.load_buffer(sys.load_resource(ready.file)), "damaged file: " .. ready.file)
	local b, from = buffer.create(img.width, STREAMS), buffer.get_stream(img.buffer, PIXELS)
	for i, name in ipairs(BYTES) do buffer.copy_stream(buffer.get_stream(b, name), 0, from, (i - 1) * img.width * 4, img.width * 4) end
	return finish_model(b, ready.bounds, path, img.width)
end

-- Buffer resource of a model recipe
function M.model(name, params)
	return get(name, params, function(r, path)
		local m = recipe.model(r, params, M.detail)
		local b, s = buffer.create(#m.pos / 3, STREAMS), {}
		for i, stream in ipairs(BYTES) do s[i] = buffer.get_stream(b, stream) end
		return finish_model(b, m:bounds(), path, picture.put(m, s[1], s[2], s[3], s[4]))
	end, open_model)
end

local function open_sound(wav, path) return resource.create_sound_data(path .. ".wavc", { data = wav }), #wav end

-- Call once when the loading ends: gives back the memory used to load and build
function M.finish()
	if jit then jit.flush() end
	collectgarbage(); collectgarbage()
end

-- Loads models before the match, so nothing stops the game in the middle
function M.prepare(names) for _, name in ipairs(names) do M.model(name) end M.finish() end

-- Shows a model recipe on a mesh component
function M.attach(url, name, params) go.set(url, "vertices", M.model(name, params)) end

-- Puts a sound recipe on a sound component
function M.sound(url, name, params)
	go.set(url, "sound", get(name, params, function(r, path) return open_sound(recipe.sound(r, params):wav(), path) end, function(ready, path) return open_sound(sys.load_resource(ready.file), path) end))
end
return M
