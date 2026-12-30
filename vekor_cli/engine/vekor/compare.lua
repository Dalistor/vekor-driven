-- Checks a state table against a scenario condition: { score = ">=3", screen = "play" }. Pure Lua.
local M = {}
local OPS = {
	[">="] = function(a, b) return a >= b end, ["<="] = function(a, b) return a <= b end, ["~="] = function(a, b) return a ~= b end,
	[">"] = function(a, b) return a > b end, ["<"] = function(a, b) return a < b end,
}

function M.one(actual, wanted)
	if type(wanted) == "string" then
		local op, value = wanted:match("^([<>~]=?)%s*(.+)$")
		if op and OPS[op] then
			if op == "~=" then return tostring(actual) ~= value end
			return type(actual) == "number" and tonumber(value) ~= nil and OPS[op](actual, tonumber(value))
		end
	end
	if type(actual) == "number" and type(wanted) == "number" then return math.abs(actual - wanted) < 1e-6 end
	return actual == wanted
end

-- list of texts, one for each condition that is not met
function M.all(state, conditions)
	local wrong = {}
	for k, wanted in pairs(conditions or {}) do
		if state[k] == nil then wrong[#wrong + 1] = "the state has no '" .. k .. "'"
		elseif not M.one(state[k], wanted) then wrong[#wrong + 1] = k .. " is " .. tostring(state[k]) .. ", expected " .. tostring(wanted) end
	end
	table.sort(wrong)
	return wrong
end
return M
