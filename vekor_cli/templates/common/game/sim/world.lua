-- Rules of a match. Pure Lua: no engine calls, so tests run in milliseconds and the look can change freely.
-- Positions in meters, center of the arena at 0,0. The view reads the tables and the events; it never writes here.
local rng = require "vekor.rng"
local num = require "vekor.num"
local M = {}

function M.new(tuning, seed)
	local w = { t = tuning, rng = rng.new(seed), time = tuning.match.seconds, clock = 0, score = 0, lives = tuning.player.lives, result = nil, events = {}, gems = {}, hunters = {}, next_id = 0 }
	w.player = { x = 0, y = 0, vx = 0, vy = 0, safe = 0, facing = 0 }
	for _ = 1, tuning.gems.at_once do M.add_gem(w) end
	w.next_hunter = tuning.hunters.first
	return w
end

local function emit(w, name, x, y) w.events[#w.events + 1] = { name = name, x = x, y = y } end
local function id(w) w.next_id = w.next_id + 1; return w.next_id end
local function apart(a, b, r) return (a.x - b.x) ^ 2 + (a.y - b.y) ^ 2 >= r * r end

-- A point of the arena at least `far` from the player
local function free_place(w, margin, far)
	local a, p = w.t.arena, nil
	for _ = 1, 30 do
		p = { x = w.rng:range(margin - a.half_width, a.half_width - margin), y = w.rng:range(margin - a.half_height, a.half_height - margin) }
		if apart(p, w.player, far) then break end
	end
	return p
end

function M.add_gem(w)
	local p = free_place(w, 1.5, 4)
	w.gems[#w.gems + 1] = { id = id(w), x = p.x, y = p.y }
end

local function add_hunter(w)
	local p = free_place(w, 1, w.t.hunters.min_distance)
	w.hunters[#w.hunters + 1] = { id = id(w), x = p.x, y = p.y, vx = 0, vy = 0, wake = w.t.hunters.wake }
	emit(w, "hunter", p.x, p.y)
end

local function move_player(w, dt, dx, dy)
	local p, t, a = w.player, w.t.player, w.t.arena
	local rate = (dx ~= 0 or dy ~= 0) and t.acceleration or t.braking
	p.vx, p.vy = num.approach(p.vx, dx * t.speed, rate * dt), num.approach(p.vy, dy * t.speed, rate * dt)
	p.x, p.y = p.x + p.vx * dt, p.y + p.vy * dt
	local lx, ly = a.half_width - t.radius, a.half_height - t.radius
	if math.abs(p.x) > lx then p.x, p.vx = num.clamp(p.x, -lx, lx), 0 end
	if math.abs(p.y) > ly then p.y, p.vy = num.clamp(p.y, -ly, ly), 0 end
	if p.vx ^ 2 + p.vy ^ 2 > 0.05 then p.facing = math.atan2(p.vy, p.vx) end
	p.safe = math.max(0, p.safe - dt)
end

local function move_hunters(w, dt)
	local t, p = w.t.hunters, w.player
	for i, h in ipairs(w.hunters) do
		if h.wake > 0 then h.wake = h.wake - dt
		else
			local dx, dy = p.x - h.x, p.y - h.y
			local d = math.max(1e-6, math.sqrt(dx * dx + dy * dy))
			dx, dy = dx / d, dy / d
			for j, o in ipairs(w.hunters) do                                  -- they spread out instead of piling up
				if i ~= j then
					local ox, oy = h.x - o.x, h.y - o.y
					local q = ox * ox + oy * oy
					if q < t.spread ^ 2 and q > 1e-9 then dx, dy = dx + ox / q, dy + oy / q end
				end
			end
			h.vx, h.vy = num.approach(h.vx, dx * t.speed, t.acceleration * dt), num.approach(h.vy, dy * t.speed, t.acceleration * dt)
			h.x, h.y = h.x + h.vx * dt, h.y + h.vy * dt
			if p.safe <= 0 and not apart(h, p, t.radius + w.t.player.radius) then
				w.lives, p.safe = w.lives - 1, w.t.player.safe_seconds
				p.vx, p.vy, h.vx, h.vy = dx * t.push, dy * t.push, -dx * t.push, -dy * t.push
				emit(w, "hurt", p.x, p.y)
			end
		end
	end
end

local function collect(w)
	local reach = w.t.player.radius + w.t.gems.radius
	for i = #w.gems, 1, -1 do
		local g = w.gems[i]
		if not apart(g, w.player, reach) then
			table.remove(w.gems, i)
			w.score = w.score + 1
			emit(w, "gem", g.x, g.y)
			M.add_gem(w)
		end
	end
end

local function finish(w, result) w.result = result; emit(w, result, w.player.x, w.player.y) end

-- dx, dy: wanted direction, up to length 1
function M.step(w, dt, dx, dy)
	if w.result then return end
	w.clock, w.time = w.clock + dt, math.max(0, w.time - dt)
	move_player(w, dt, dx, dy)
	collect(w)
	if #w.hunters < w.t.hunters.most and w.clock >= w.next_hunter then add_hunter(w); w.next_hunter = w.next_hunter + w.t.hunters.every end
	move_hunters(w, dt)
	if w.lives <= 0 then finish(w, "lost") elseif w.score >= w.t.match.goal then finish(w, "won") elseif w.time <= 0 then finish(w, "lost") end
end
return M
