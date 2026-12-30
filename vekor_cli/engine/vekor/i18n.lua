-- Every text shown in the game comes from /locale/<language>.json; the code only knows keys.
local M = { languages = {}, fallback = nil, current = nil }
local tables = {}

function M.read(lang)
	local raw = sys.load_resource("/locale/" .. lang .. ".json")
	assert(raw, "missing locale file: " .. lang)
	return json.decode(raw)
end

-- languages: codes with a file, the first one is the fallback. lang: a code or "auto" (system language)
function M.start(languages, lang)
	M.languages, M.fallback = languages, languages[1]
	if lang == nil or lang == "auto" then
		lang = M.fallback
		local wanted = (sys.get_sys_info().device_language or ""):lower()
		for _, code in ipairs(languages) do if wanted ~= "" and code:lower():sub(1, 2) == wanted:sub(1, 2) then lang = code break end end
	end
	for _, code in ipairs({ M.fallback, lang }) do tables[code] = tables[code] or M.read(code) end
	M.current = lang
end

-- t("hud.score", { value = 3 }) replaces {value}
function M.t(key, params)
	local text = tables[M.current][key] or tables[M.fallback][key] or key
	if params then text = text:gsub("{([%w_]+)}", function(k) if params[k] ~= nil then return tostring(params[k]) end end) end
	return text
end
return M
