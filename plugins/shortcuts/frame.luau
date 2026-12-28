-- Keep the frame on the wallpaper plane and outside pointer hit testing.
-- Reuse the theme's per-output artwork and the existing day/night schedule.
local output = nil
local last = nil
function update()
    output = output or layer.outputName()
    if not output then return end
    local config = noctalia.getSetting("desktop_widgets")
    local spec = config.widget["aura-" .. output]
    local path = if config.enabled and spec then spec.settings.image_path else ""
    if path == last then return end
    last = path
    local nodes = {}
    if path ~= "" then
        local w,h = spec.placement_width,spec.placement_height
        for _,screen in ipairs(noctalia.outputs()) do
            if screen.name == output then w,h = screen.width,screen.height end
        end
        table.insert(nodes,ui.image({path=path,width=w,height=h,fit="stretch"}))
    end
    layer.render(ui.column({flexGrow=1},nodes))
end
function onConfigChanged() update() end
noctalia.setUpdateInterval(3600000)
