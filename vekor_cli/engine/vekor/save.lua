-- Saved data with defaults and versions. A damaged or old file never stops the game.
local M = {}

-- Keeps only known keys with the right type and an allowed value
function M.merge(defaults, stored, choices)
	local out = {}
	for k, v in pairs(defaults) do
		local s = type(stored) == "table" and stored[k]
		if type(s) == type(v) and type(v) == "table" and next(v) ~= nil and type(next(v)) == "string" then s = M.merge(v, s) end
		if type(s) ~= type(v) then s = v end
		if choices and choices[k] then
			local allowed = false
			for _, c in ipairs(choices[k]) do if c == s then allowed = true break end end
			if not allowed then s = v end
		end
		out[k] = s
	end
	return out
end

-- o: app, name, defaults, choices, version, migrate(data, from_version)
function M.open(o)
	local path, version = sys.get_save_file(o.app, o.name), o.version or 1
	local ok, file = pcall(sys.load, path)
	local data = ok and file.data or {}
	if ok and o.migrate and file.version and file.version < version then
		local done, moved = pcall(o.migrate, data, file.version)
		data = done and moved or {}
	end
	local S = { values = M.merge(o.defaults, data, o.choices) }
	function S.write() return sys.save(path, { version = version, data = S.values }) end
	return S
end
return M
