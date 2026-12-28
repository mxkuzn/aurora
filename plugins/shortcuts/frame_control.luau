-- Map the decoration after Noctalia has created its wallpaper surfaces.
-- Only output changes and desktop enable/disable need a fresh layer.
local pending = true
local first = true
local visible = false
local remap = true
local function schedule()
    pending = true
    noctalia.setUpdateInterval(600)
end
function onOutputsChanged() remap = true; schedule() end
function onConfigChanged() schedule() end
function onResume() remap = true; schedule() end
function update()
    if first then
        first = false
        schedule()
        return
    end
    if not pending then return end
    pending = false
    noctalia.setUpdateInterval(3600000)
    local conf = noctalia.getSetting("desktop_widgets")
    local framed = false
    if conf and conf.enabled and conf.widget_order then
        for _,id in ipairs(conf.widget_order) do
            if id:match("^aura%-") then framed = true break end
        end
    end
    -- Keep both surfaces when only the palette or another widget changed.
    -- The layer receives its own onConfigChanged for artwork updates.
    if framed == visible and not remap then return end
    if visible or remap then noctalia.layer.hide("frame") end
    remap = false
    visible = framed
    if framed then
        noctalia.layer.show("frame")
    end
end
schedule()
