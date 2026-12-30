-- Builds sounds from code. Pure Lua: runs in the game, in the tests and in the `vekor forge` tools.
-- Layers (tone, noise, pluck) add to the same track; effects change what is already there.
local M = {}
local Sound = {}
Sound.__index = Sound
local sin, pi, floor, max, min, abs, exp = math.sin, math.pi, math.floor, math.max, math.min, math.abs, math.exp

function M.new(rate, length, rng)
	local s = setmetatable({ rate = rate or 22050, rng = rng, n = 0 }, Sound)
	s.n = floor(s.rate * length + 0.5)
	for i = 1, s.n do s[i] = 0 end
	return s
end

-- Attack up to 1, then falls: decay "exp" (default), "linear" or "hold" (fades only at the end)
local function envelope(o, dur)
	local a, r, kind = o.attack or 0.002, o.release or 0.005, o.decay or "exp"
	return function(t)
		local e = t < a and t / a or 1
		if kind == "exp" then e = e * exp(-5 * max(0, t - a) / max(1e-6, dur - a)) elseif kind == "linear" then e = e * max(0, 1 - (t - a) / max(1e-6, dur - a)) end
		if t > dur - r then e = e * max(0, (dur - t) / r) end             -- never ends with a click
		return e
	end
end

local WAVES = {
	sine = function(p) return sin(2 * pi * p) end,
	triangle = function(p) return 4 * abs(p - floor(p + 0.5)) - 1 end,
	-- few harmonics instead of a sharp edge: no aliasing noise at low sample rates
	square = function(p, f, rate) local v = 0; for k = 1, 9, 2 do if f * k > rate * 0.45 then break end; v = v + sin(2 * pi * p * k) / k end; return v * 1.1 end,
	saw = function(p, f, rate) local v = 0; for k = 1, 10 do if f * k > rate * 0.45 then break end; v = v + sin(2 * pi * p * k) / k end; return v * 0.62 end,
}

-- freq Hz, to = final frequency, wave, at, dur, gain, attack, decay, release, vibrato { hz, semitones }, fm { ratio, index }, harmonics { gain, ... }
function Sound:tone(o)
	local rate, at, dur = self.rate, o.at or 0, o.dur or (self.n / self.rate - (o.at or 0))
	local wave, env, gain, f0, f1 = assert(WAVES[o.wave or "sine"], "unknown wave"), envelope(o, dur), o.gain or 0.5, o.freq or 440, o.to or o.freq or 440
	local first, phase, mod = floor(at * rate), 0, 0
	for i = 0, floor(dur * rate) - 1 do
		local k = first + i + 1
		if k > self.n then break end
		local t = i / rate
		local f = f0 * (f1 / f0) ^ (t / dur)
		if o.vibrato then f = f * 2 ^ (o.vibrato[2] / 12 * sin(2 * pi * o.vibrato[1] * t)) end
		phase = phase + f / rate
		local e, p = env(t), phase
		if o.fm then mod = mod + f * o.fm[1] / rate; p = p + o.fm[2] * e * sin(2 * pi * mod) / (2 * pi) end
		local v = wave(p, f, rate)
		if o.harmonics then for h, g in ipairs(o.harmonics) do if f * (h + 1) < rate * 0.45 then v = v + g * sin(2 * pi * phase * (h + 1)) end end end
		self[k] = self[k] + v * e * gain
	end
	return self
end

-- Filtered noise: wind, steps, explosions. lowpass / highpass in Hz, lowpass_to = final cutoff, swell { hz, depth } moves the volume
function Sound:noise(o)
	local rate, at, dur = self.rate, o.at or 0, o.dur or (self.n / self.rate - (o.at or 0))
	local env, gain, first = envelope(o, dur), o.gain or 0.5, floor(at * rate)
	local c0 = o.lowpass or rate * 0.45
	local c1, a, b, hp, last = o.lowpass_to or c0, 0, 0, 0, 0
	for i = 0, floor(dur * rate) - 1 do
		local k = first + i + 1
		if k > self.n then break end
		local t = i / rate
		local g = 1 - exp(-2 * pi * c0 * (c1 / c0) ^ (t / dur) / rate)
		a = a + g * (self.rng:next() * 2 - 1 - a); b = b + g * (a - b)
		local v = b
		if o.highpass then local r = exp(-2 * pi * o.highpass / rate); hp = r * (hp + v - last); last = v; v = hp end
		if o.swell then v = v * (1 - o.swell[2] * (0.5 + 0.5 * sin(2 * pi * o.swell[1] * t))) end
		self[k] = self[k] + v * env(t) * gain / math.sqrt(g / (2 - g) + 1e-4) * 0.6
	end
	return self
end

-- Plucked string or metal (Karplus-Strong). damp 0..1: higher dies faster
function Sound:pluck(o)
	local size = max(2, floor(self.rate / (o.freq or 220) + 0.5))
	local ring, first, damp, gain = {}, floor((o.at or 0) * self.rate), 1 - (o.damp or 0.02), o.gain or 0.5
	for i = 1, size do ring[i] = self.rng:next() * 2 - 1 end
	local last = first + floor((o.dur or 10) * self.rate)
	for i = 0, min(self.n, last) - first - 1 do
		local j = i % size + 1
		local v = ring[j]
		ring[j] = (v + ring[j % size + 1]) * 0.5 * damp
		self[first + i + 1] = self[first + i + 1] + v * gain * min(1, (min(self.n, last) - first - i) / (0.005 * self.rate))
	end
	return self
end

-- ---- effects
function Sound:lowpass(hz)
	local g, a = 1 - exp(-2 * pi * hz / self.rate), 0
	for i = 1, self.n do a = a + g * (self[i] - a); self[i] = a end
	return self
end
function Sound:drive(amount) for i = 1, self.n do local v = self[i] * amount; self[i] = v / (1 + abs(v)) end return self end
function Sound:echo(time, feedback)
	local d = floor(time * self.rate)
	for i = d + 1, self.n do self[i] = self[i] + self[i - d] * feedback end
	return self
end
-- Blends the end into the start, so a looping sound has no seam. The track gets shorter by `time`
function Sound:loop(time)
	local d = min(floor((time or 0.25) * self.rate), floor(self.n / 2))
	local tail = self.n - d
	for i = 1, d do local k = i / d; self[i] = self[i] * math.sqrt(k) + self[tail + i] * math.sqrt(1 - k) end
	for i = tail + 1, self.n do self[i] = nil end
	self.n = tail
	return self
end
function Sound:peak() local p = 0; for i = 1, self.n do p = max(p, abs(self[i])) end return p end
function Sound:normalize(level)
	local p = self:peak()
	if p > 1e-6 then local g = (level or 0.8) / p; for i = 1, self.n do self[i] = self[i] * g end end
	return self
end

-- 16 bit mono WAV file as a string
function Sound:wav()
	local char = string.char
	local function u32(v) return char(v % 256, floor(v / 256) % 256, floor(v / 65536) % 256, floor(v / 16777216) % 256) end
	local function u16(v) return char(v % 256, floor(v / 256) % 256) end
	local out = { "RIFF" .. u32(36 + self.n * 2) .. "WAVEfmt " .. u32(16) .. u16(1) .. u16(1) .. u32(self.rate) .. u32(self.rate * 2) .. u16(2) .. u16(16) .. "data" .. u32(self.n * 2) }
	local part = {}
	for i = 1, self.n do
		local v = floor(max(-1, min(1, self[i])) * 32767 + 0.5) % 65536
		part[#part + 1] = char(v % 256, floor(v / 256))
		if #part == 4096 then out[#out + 1] = table.concat(part); part = {} end
	end
	out[#out + 1] = table.concat(part)
	return table.concat(out)
end
return M
