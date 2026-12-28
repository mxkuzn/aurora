local home = noctalia.getenv("HOME")
function onClick()
    noctalia.runAsync({home.."/.local/bin/aurora-orbit","center"})
end
function onRightClick()
    noctalia.runAsync({"noctalia","msg","panel-toggle","control-center","system"})
end
function update()
    barWidget.setGlyph("adjustments-horizontal")
    barWidget.setGlyphColor("primary")
    barWidget.setText("")
    barWidget.setTooltip("Orbit  ·  Right-click for Noctalia")
end
noctalia.setUpdateInterval(3600000)
