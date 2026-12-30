-- Faces +X
local mesh = require "vekor.forge.mesh"
return { kind = "model", params = {}, build = function(m)
	m:shape({ outline = mesh.circle(0.70, 28), color = "#0d1020" })
	m:shape({ outline = mesh.circle(0.60, 28), color = "#ffd166", z = 0.1 })
	m:shape({ outline = mesh.circle(0.46, 24), color = "#ffe29a", at = { 0.05, 0.05, 0.2 } })
	for _, y in ipairs({ 0.2, -0.2 }) do
		m:shape({ outline = mesh.circle(0.15, 16, 1, 1.15), color = "#ffffff", at = { 0.28, y, 0.3 } })
		m:shape({ outline = mesh.circle(0.075, 12), color = "#141726", at = { 0.34, y, 0.4 } })
	end
end }
