-- Small number helpers.
local M = {}
function M.clamp(v, low, high) return v < low and low or v > high and high or v end
function M.lerp(a, b, t) return a + (b - a) * t end
-- Moves a towards b by at most `step`
function M.approach(a, b, step) if a < b then return math.min(a + step, b) end return math.max(a - step, b) end
-- Smooth follow that behaves the same at any frame rate; rate = how fast (per second)
function M.damp(a, b, rate, dt) return b + (a - b) * math.exp(-rate * dt) end
return M
