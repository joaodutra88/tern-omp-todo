-- Docks omp's todo list above its status line in one of three layouts (css/). See README.md.
local LAYOUTS = {
	{ id = "trail", label = "Trail", detail = "a bar with one segment per task, and the current task" },
	{ id = "list", label = "List", detail = "the last done, the current and the next task" },
	{ id = "card", label = "Card", detail = "the phase, the current and the next task, in a card" },
}
local DEFAULT_LAYOUT = "list"

local function saved(key: string): any
	local ok, v = pcall(tern.kv.get, key)
	return if ok then v else nil
end

local function layout(): string
	local id = saved("layout")
	for _, l in LAYOUTS do
		if l.id == id then
			return id
		end
	end
	return DEFAULT_LAYOUT
end

-- Minimized installs no CSS at all, so omp's own pill shows exactly as without the plugin.
-- shortcut: other open windows keep their look until Tern restarts; poll tern.kv if that starts to matter.
local function apply()
	local minimized = saved("minimized") == true
	tern.css("base", if minimized then "" else tern.fs.read("css/base.css"))
	tern.css("layout", if minimized then "" else tern.fs.read("css/" .. layout() .. ".css"))
end

tern.command({
	id = "minimize",
	title = "omp todo: minimize or restore",
	icon = "list",
	keys = { "ctrl+shift+u" },
	run = function()
		tern.kv.set("minimized", saved("minimized") ~= true)
		apply()
	end,
})

tern.command({
	id = "layout",
	title = "omp todo: layout…",
	icon = "list",
	run = function(cx)
		local current = layout()
		local items = {}
		for _, l in LAYOUTS do
			table.insert(items, { label = l.label, detail = l.detail, id = l.id, current = l.id == current })
		end
		cx:pick({ items = items, placeholder = "Layout of omp's todo list", icon = "list" }):next(function(item)
			if item then
				tern.kv.set("layout", item.id)
				tern.kv.set("minimized", false)
				apply()
			end
		end)
	end,
})

apply()
