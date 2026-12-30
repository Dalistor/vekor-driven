-- Helpers to build screens from code. Sizes are in the units of the project window; the engine scales them.
local M = {}
local v3 = vmath.vector3
function M.color(hex, alpha) local r, g, b = hex:match("^#(%x%x)(%x%x)(%x%x)$"); return vmath.vector4(tonumber(r, 16) / 255, tonumber(g, 16) / 255, tonumber(b, 16) / 255, alpha or 1) end

-- o: x, y, w, h, color, parent, pivot, xanchor, yanchor
function M.box(o)
	local n = gui.new_box_node(v3(o.x or 0, o.y or 0, 0), v3(o.w, o.h, 0))
	gui.set_color(n, o.color)
	gui.set_pivot(n, o.pivot or gui.PIVOT_CENTER)
	gui.set_xanchor(n, o.xanchor or gui.ANCHOR_NONE); gui.set_yanchor(n, o.yanchor or gui.ANCHOR_NONE)
	if o.adjust then gui.set_adjust_mode(n, o.adjust) end
	if o.parent then gui.set_parent(n, o.parent) end
	return n
end

-- o: x, y, text, size (height of the letters), color, parent, pivot, xanchor, yanchor. The label font has 32 units
function M.text(o)
	local n = gui.new_text_node(v3(o.x or 0, o.y or 0, 0), o.text or "")
	gui.set_font(n, "label"); gui.set_color(n, o.color)
	gui.set_pivot(n, o.pivot or gui.PIVOT_CENTER)
	gui.set_xanchor(n, o.xanchor or gui.ANCHOR_NONE); gui.set_yanchor(n, o.yanchor or gui.ANCHOR_NONE)
	local s = (o.size or 24) / 32
	gui.set_scale(n, v3(s, s, 1))
	if o.parent then gui.set_parent(n, o.parent) end
	return n
end
return M
