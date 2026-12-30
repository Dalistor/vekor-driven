-- Rules of the match. Each function is one test; t.data("tuning") reads data/tuning.json.
local world = require "game.sim.world"
local bot = require "game.sim.bot"
local T = {}
local DT = 1 / 60

function T.diagonal_is_not_faster(t)
	local w = world.new(t.data("tuning"), 1); w.t.hunters.most = 0
	local k = math.sqrt(0.5)
	for _ = 1, 40 do world.step(w, DT, k, k) end
	t.near(math.sqrt(w.player.vx ^ 2 + w.player.vy ^ 2), w.t.player.speed, 0.01)
end

function T.player_stays_in_the_arena(t)
	local w = world.new(t.data("tuning"), 1); w.t.hunters.most = 0
	for _ = 1, 300 do world.step(w, DT, 1, 0) end
	t.near(w.player.x, w.t.arena.half_width - w.t.player.radius, 1e-6)
end

function T.one_hit_costs_one_life(t)
	local w = world.new(t.data("tuning"), 1); w.t.hunters.most = 0
	w.hunters[1] = { id = 99, x = 0.5, y = 0, vx = 0, vy = 0, wake = 0 }
	for _ = 1, 30 do world.step(w, DT, 0, 0) end
	t.eq(w.lives, w.t.player.lives - 1)
end

function T.same_seed_same_match(t)
	local function play() local w = world.new(t.data("tuning"), 5); for _ = 1, 1200 do world.step(w, DT, bot.direction(w)) end return w.player.x .. "/" .. w.player.y .. "/" .. w.score end
	t.eq(play(), play())
end

-- Balance: the bot stands for an average player. Change data/tuning.json, not this range, unless the target changes.
function T.balance_the_match_is_fair(t)
	local wins, n = 0, 60
	for seed = 1, n do
		local w = world.new(t.data("tuning"), seed)
		while not w.result do world.step(w, DT, bot.direction(w)) end
		if w.result == "won" then wins = wins + 1 end
	end
	t.note(("bot wins %d of %d matches"):format(wins, n))
	t.ok(wins / n >= 0.6 and wins / n <= 0.9, "win rate out of range: " .. wins / n)
end
return T
