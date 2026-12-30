-- Lets `vekor play` drive the game: runs a scenario file, checks the results and asks for pictures.
-- Only works in debug builds, and only when the game is started with a scenario.
local input = require "vekor.input"
local compare = require "vekor.compare"
local M = { active = false, seed = nil }
local game, scenario, out, speed
local index, step, elapsed, failures, waiting, frames = 0, nil, 0, {}, nil, 0
local cost, worst, count, memory = 0, 0, 0, 0
local shot_number = 0

local function report(t) print("VEKOR " .. json.encode(t)) end

-- game: { state = function() return table end, bots = { name = function() }, calls = { name = function(argument) } }
function M.start(options)
	local path = sys.get_config_string("vekor.scenario", "")
	if path == "" or not sys.get_engine_info().is_debug then return false end
	local file = assert(io.open(path, "rb"), "cannot read the scenario " .. path)
	scenario = json.decode(file:read("*a")); file:close()
	game, out, speed = options, sys.get_config_string("vekor.out", "."), sys.get_config_int("vekor.speed", scenario.speed or 8)
	M.active, M.seed, input.automatic = true, scenario.seed or 1, true
	return true
end

local function fail(text) failures[#failures + 1] = "step " .. index .. ": " .. text end

local function finish()
	local forge = package.loaded["vekor.forge"]
	report({ event = "end", failures = failures, steps = index, state = game.state(), forge = forge and forge.stats or {},
		rules = { steps = count, average_ms = count > 0 and cost / count * 1000 or 0, worst_ms = worst * 1000 }, lua_kb = collectgarbage("count"), lua_kb_start = memory })
	M.active = false
	sys.exit(#failures == 0 and 0 or 1)
end

local function begin_step()
	index = index + 1
	step, elapsed = scenario.steps[index], 0
	if not step then finish() return end
	if step.call then
		local fn = game.calls and game.calls[step.call]
		if fn then fn(step.with) else fail("unknown call '" .. step.call .. "'") end
	end
	if step.bot and not (game.bots and game.bots[step.bot]) then fail("unknown bot '" .. step.bot .. "'"); step.bot = nil end
	for name, v in pairs(step.hold or {}) do input.force(name, v) end
	if step.tap then input.force(step.tap, 1) end
end

local function end_step()
	input.release()
	local state = game.state()
	for _, text in ipairs(compare.all(state, step.expect)) do fail(text) end
	if step.shot then waiting = { name = step.shot, frames = 0 } else begin_step() end
end

-- Runs before each rules step. Returns false when the rules should not advance
function M.before(dt)
	if not M.active then return true end
	if index == 0 then memory = collectgarbage("count"); begin_step() end
	if waiting or not M.active then return false end
	if step.bot then game.bots[step.bot]() end
	M.from = socket.gettime()
	return true
end

-- Runs after each rules step
function M.after(dt)
	if not M.active or waiting then return end
	local t = socket.gettime() - M.from
	cost, count = cost + t, count + 1
	if t > worst then worst = t end
	if step.tap and elapsed == 0 then input.force(step.tap, 0) end
	elapsed = elapsed + dt
	if step["until"] then
		if #compare.all(game.state(), step["until"]) == 0 then end_step()
		elseif elapsed >= (step.timeout or 10) then fail("not reached in " .. (step.timeout or 10) .. " s: " .. table.concat(compare.all(game.state(), step["until"]), "; ")); end_step() end
	elseif elapsed >= (step["for"] or 0) - 1e-6 then end_step() end
end

-- Once per drawn frame. Returns how many rules steps to run
function M.frame()
	if not waiting then return speed end
	waiting.frames = waiting.frames + 1
	if waiting.frames == 4 then                                         -- the picture on screen is now the current state
		shot_number = shot_number + 1
		waiting.ack = out .. "/shot-" .. shot_number .. ".ok"
		report({ event = "shot", name = waiting.name, ack = waiting.ack, state = game.state() })
	elseif waiting.ack then
		local f = io.open(waiting.ack, "rb")
		if f then f:close(); waiting = nil; begin_step() end
	end
	return 0
end
return M
