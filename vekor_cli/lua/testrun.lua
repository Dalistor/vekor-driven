-- Runs the pure Lua tests of a game. Arguments: data file (Lua table), then the test files.
hash = hash or function(s) return s end
local tests = { ... }
local data = dofile(table.remove(tests, 1))
local passed, failed = 0, 0

local function copy(v) if type(v) ~= "table" then return v end local o = {}; for k, x in pairs(v) do o[k] = copy(x) end return o end
local function context(name)
	local t = {}
	function t.ok(value, text) if not value then error(text or "expected a true value", 2) end end
	function t.eq(a, b) if a ~= b then error(("got %s, expected %s"):format(tostring(a), tostring(b)), 2) end end
	function t.near(a, b, tolerance) if math.abs(a - b) > (tolerance or 1e-6) then error(("got %s, expected %s (tolerance %s)"):format(a, b, tolerance or 1e-6), 2) end end
	function t.data(file) return copy(assert(data[file], "no data/" .. file .. ".json")) end   -- a fresh copy for each test
	function t.note(text) print("note\t" .. name .. "\t" .. text) end
	return t
end

for _, path in ipairs(tests) do
	local ok, list = pcall(dofile, path)
	if not ok then failed = failed + 1; print("fail\t" .. path .. "\t" .. tostring(list))
	else
		local names = {}
		for name in pairs(list) do names[#names + 1] = name end
		table.sort(names)
		for _, name in ipairs(names) do
			local from = os.clock()
			local good, err = xpcall(function() list[name](context(name)) end, function(e) return tostring(e) end)
			if good then passed = passed + 1; print(("pass\t%s:%s\t%.0f"):format(path, name, (os.clock() - from) * 1000))
			else failed = failed + 1; print("fail\t" .. path .. ":" .. name .. "\t" .. err) end
		end
	end
end
print("total\t" .. passed .. "\t" .. failed)
os.exit(failed == 0 and 0 or 1)
