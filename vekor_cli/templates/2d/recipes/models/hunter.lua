local mesh = require "vekor.forge.mesh"
return { kind = "model", params = {}, build = function(m)
	m:shape({ outline = mesh.star(8, 0.80, 0.48), color = "#2a0a18" })
	m:shape({ outline = mesh.star(8, 0.68, 0.42), color = "#ef476f", z = 0.1 })
	m:shape({ outline = mesh.circle(0.32, 20), color = "#7a1230", z = 0.2 })
	m:shape({ outline = mesh.circle(0.15, 14), color = "#ffe3ea", z = 0.3 })
end }
