return { kind = "model", params = { color = "#ffffff" }, variants = { { color = "#5eead4" }, { color = "#ff5d73" } }, build = function(m, p)
	m:shape({ outline = { { -0.14, -0.12 }, { 0.18, 0 }, { -0.1, 0.14 } }, color = p.color })
end }
