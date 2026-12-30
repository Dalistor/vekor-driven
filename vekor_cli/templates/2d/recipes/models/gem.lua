return { kind = "model", params = {}, build = function(m)
	m:shape({ outline = { { 0, -0.64 }, { 0.54, 0.14 }, { 0.3, 0.5 }, { -0.3, 0.5 }, { -0.54, 0.14 } }, color = "#0f3d3e" })
	m:shape({ outline = { { 0, -0.5 }, { 0.42, 0.12 }, { 0.24, 0.4 }, { -0.24, 0.4 }, { -0.42, 0.12 } }, color = "#2dd4bf", z = 0.1 })
	m:shape({ outline = { { 0, -0.5 }, { 0.16, 0.12 }, { -0.16, 0.12 } }, color = "#99f6e4", z = 0.2 })
	m:shape({ outline = { { -0.42, 0.12 }, { -0.16, 0.12 }, { -0.24, 0.4 } }, color = "#ccfbf1", z = 0.2 })
end }
