-- Finds errors without running the game. Input: file names on stdin. Output: "<kind>\t<file>\t<line>\t<detail>".
-- Reads the compiled bytecode, so comments and strings never confuse it.
local bc = require "jit.bc"
local KNOWN = {}
for name in ([[_G assert collectgarbage error getmetatable ipairs load loadstring next pairs pcall print rawequal rawget rawset require select setmetatable tonumber tostring type unpack xpcall
	coroutine debug io math os package string table bit jit
	b2d buffer camera collectionfactory collectionproxy compute crash factory font go graphics gui hash hash_to_hex hashmap html5 http iac iap image json label liveupdate model msg particlefx physics pprint profiler push render resource socket sound sprite sys tilemap timer types vmath webview window zlib
	]]):gmatch("%S+") do KNOWN[name] = true end
local PURE_FORBIDDEN = {}
for name in ("buffer camera collectionfactory collectionproxy factory go graphics gui label model msg particlefx physics profiler render resource socket sound sprite sys tilemap timer vmath window http io os"):gmatch("%S+") do PURE_FORBIDDEN[name] = true end
local CALLBACKS = {}
for name in ("init final update fixed_update late_update on_message on_input on_reload"):gmatch("%S+") do CALLBACKS[name] = true end

local function out(...) io.write(table.concat({ ... }, "\t"), "\n") end

for path in io.lines() do
	local fn, err = loadfile(path)
	if not fn then
		local line = err:match(":(%d+):") or "0"
		out("syntax", path, line, (err:gsub("^.-:%d+: ", "")))
	else
		local text = {}
		bc.dump(fn, { write = function(_, ...) for _, s in ipairs({ ... }) do text[#text + 1] = s end end, flush = function() end, close = function() end }, true)
		local script, first = path:match("%.[%w_]*script$") ~= nil, "0"
		local pure = path:match("game/sim/") or path:match("^recipes/") or path:match("/recipes/")
		for line in table.concat(text):gmatch("[^\n]+") do
			first = line:match("^%-%- BYTECODE %-%- .-:(%d+)%-") or first
			local op, name = line:match("%s(G[GS]ET)%s.-; \"([^\"]*)\"")
			if op == "GSET" and not (script and CALLBACKS[name]) then out("global", path, first, name)
			elseif op == "GGET" then
				if not KNOWN[name] and not CALLBACKS[name] then out("unknown", path, first, name)
				elseif pure and PURE_FORBIDDEN[name] then out("layer", path, first, name) end
			end
		end
	end
end
