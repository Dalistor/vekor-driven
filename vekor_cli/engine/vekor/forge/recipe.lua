-- Runs a recipe. A recipe is a table: kind = "model" or "sound", params = default values, build = function(target, params, rng).
local mesh = require "vekor.forge.mesh"
local synth = require "vekor.forge.synth"
local rng = require "vekor.rng"
local M = {}

local function values(recipe, params)
	local p = {}
	for k, v in pairs(recipe.params or {}) do p[k] = v end
	for k, v in pairs(params or {}) do
		if p[k] == nil then error("the recipe has no parameter '" .. tostring(k) .. "'", 3) end
		p[k] = v
	end
	return p
end

-- Name of one version of a recipe: the same for the ready files and for the game
function M.key(name, recipe, params)
	local parts = {}
	for k, v in pairs(values(recipe, params)) do parts[#parts + 1] = k .. "=" .. tostring(v) end
	table.sort(parts)
	return name .. "(" .. table.concat(parts, ",") .. ")"
end

function M.model(recipe, params, detail)
	assert(recipe.kind == "model", "not a model recipe")
	local p = values(recipe, params)
	local m = mesh.new(detail)
	recipe.build(m, p, rng.new(p.seed or 1))
	assert(#m.pos > 0, "the recipe built no triangles")
	return m
end

function M.sound(recipe, params)
	assert(recipe.kind == "sound", "not a sound recipe")
	local p = values(recipe, params)
	local r = rng.new(p.seed or 1)
	local s = synth.new(recipe.rate, recipe.length, r)
	recipe.build(s, p, r)
	return s
end
return M
