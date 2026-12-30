-- Actions by name, the same for keyboard, gamepad and automatic play.
-- `pressed` stays true until the next rules step reads it, so a quick tap is never lost.
local M = { value = {}, hits = {}, pad = false, automatic = false }
local names, DEAD = {}, 0.18

function M.define(list) for _, n in ipairs(list) do names[hash(n)] = n; M.value[n] = 0 end end

local function set(name, v, pressed)
	assert(M.value[name], "undefined action: " .. tostring(name))
	M.value[name] = v
	if pressed then M.hits[name] = true end
end

function M.on_input(id, action)
	if M.automatic or not id then return false end
	local n = names[id]
	if not n then return false end
	M.pad = action.gamepad ~= nil
	local v = action.released and 0 or math.abs(action.value or 0)
	if v == 0 and action.pressed then v = 1 end
	if action.gamepad and v < 1 then v = math.max(0, (v - DEAD) / (1 - DEAD)) end
	set(n, v, action.pressed)
	return true
end

function M.force(name, v) set(name, v, v > 0 and M.value[name] == 0) end
function M.release() for k in pairs(M.value) do M.value[k] = 0 end end
function M.down(name) return M.value[name] > 0.5 end
function M.pressed(name) return M.hits[name] == true end
function M.axis(negative, positive) return M.value[positive] - M.value[negative] end
-- Direction never longer than 1: diagonals are not faster
function M.stick(left, right, down, up)
	local x, y = M.axis(left, right), M.axis(down, up)
	local l = math.sqrt(x * x + y * y)
	if l > 1 then return x / l, y / l end
	return x, y
end
-- Call at the end of each rules step
function M.finish() for k in pairs(M.hits) do M.hits[k] = nil end end
return M
