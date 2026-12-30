-- Sounds with small variations, so repeated effects do not sound mechanical.
local M = { muted = false }
local last = {}

-- o: gain, pitch (1 = original), vary (0.06 = up to 6% higher or lower), gap (shortest time between two plays)
function M.play(url, o)
	if M.muted then return end
	o = o or {}
	local now, key = socket.gettime(), tostring(url)
	if last[key] and now - last[key] < (o.gap or 0.03) then return end
	last[key] = now
	local vary = o.vary or 0.05
	sound.play(url, { gain = o.gain or 1, speed = (o.pitch or 1) * (1 + (math.random() * 2 - 1) * vary) })
end

-- volume 0..100, with the curve that the ear expects
function M.volume(group, percent) sound.set_group_gain(group, (percent / 100) ^ 2) end
return M
