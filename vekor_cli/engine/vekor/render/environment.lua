-- Mood of 3D scenes: light, sky and fog together, so they always match. Linear colors.
-- fog_density: 0.005 = far view, 0.03 = thick. exposure: brightness of the final picture
local v3 = vmath.vector3
local M = { presets = {
	morning = { sun = v3(0.62, 0.52, -0.42), sun_color = v3(1.95, 1.55, 1.15), sky = v3(0.42, 0.52, 0.70), ground = v3(0.24, 0.20, 0.16), horizon = v3(0.66, 0.72, 0.78), zenith = v3(0.12, 0.27, 0.60), fog_density = 0.006, shadow = 0.95, clouds = 0.55, stars = 0, exposure = 0.78 },
	noon = { sun = v3(0.25, 0.92, 0.30), sun_color = v3(2.10, 1.98, 1.78), sky = v3(0.46, 0.56, 0.72), ground = v3(0.26, 0.23, 0.18), horizon = v3(0.62, 0.74, 0.86), zenith = v3(0.08, 0.24, 0.60), fog_density = 0.005, shadow = 0.95, clouds = 0.45, stars = 0, exposure = 0.74 },
	dusk = { sun = v3(-0.80, 0.24, -0.46), sun_color = v3(2.10, 0.92, 0.38), sky = v3(0.34, 0.30, 0.46), ground = v3(0.18, 0.12, 0.12), horizon = v3(0.95, 0.46, 0.26), zenith = v3(0.10, 0.11, 0.32), fog_density = 0.0075, shadow = 0.9, clouds = 0.7, stars = 0.1, exposure = 0.8 },
	night = { sun = v3(-0.35, 0.80, 0.42), sun_color = v3(0.22, 0.30, 0.52), sky = v3(0.09, 0.12, 0.22), ground = v3(0.03, 0.03, 0.05), horizon = v3(0.05, 0.08, 0.16), zenith = v3(0.006, 0.012, 0.035), fog_density = 0.01, shadow = 0.7, clouds = 0.3, stars = 1, exposure = 1.25 },
	overcast = { sun = v3(0.30, 0.90, 0.20), sun_color = v3(0.45, 0.46, 0.48), sky = v3(0.62, 0.66, 0.72), ground = v3(0.28, 0.27, 0.26), horizon = v3(0.60, 0.64, 0.68), zenith = v3(0.38, 0.43, 0.50), fog_density = 0.013, shadow = 0.35, clouds = 1, stars = 0, exposure = 0.8 },
} }

function M.get(name) return assert(M.presets[name], "unknown environment: " .. tostring(name)) end

-- Between two moods, t from 0 to 1: slow changes of time and weather
function M.blend(a, b, t)
	local out = {}
	for k, v in pairs(M.get(a)) do out[k] = v + (M.get(b)[k] - v) * t end
	return out
end
return M
