local side=false
local hidden=false
local home=noctalia.getenv("HOME")
local bin=home.."/.local/bin/"
local app=bin.."aurora"
local orbit=bin.."aurora-orbit"
local actions=if side then {
 {"calendar-month","Calendar",{orbit,"calendar"}},
 {"git-branch","Project",{orbit,"project"}},
 {"terminal-2","Terminal",{bin.."aurora-tools","drop"}},
 {"device-desktop","Displays",{app,"display"}},
 {"folder","Files",{bin.."aurora-thunar",home}},
 {"notes","Notepad",{app,"memo"}},
 {"adjustments-horizontal","Controls",{orbit,"center"}}
} else {
 {"calendar-month","Calendar",{orbit,"calendar"}},
 {"activity","System",{orbit,"system"}},
 {"terminal-2","Terminal",{bin.."aurora-tools","drop"}},
 {"layout-grid","Windows",{"/usr/bin/noctalia","msg","window-switcher"}},
 {"folder","Files",{bin.."aurora-thunar",home}},
 {"notes","Notepad",{app,"memo"}},
 {"palette","Themes",{app,"themes"}}
}
local accent="#c096fa"
local text="#f1e8ff"
local hover="#442b58"
local radius=7
local selected=nil
local lastPalette = nil
local function render()
 local cells={}
 for i,action in ipairs(actions) do
  local over=i==selected
  table.insert(cells,ui.column({
   key=tostring(i),width=46,height=46,align="center",justify="center",radius=radius,
   fill=if over then hover else "#00000000",
   onHover="onCellHover",
   onClick=function()
    if not noctalia.runAsync(action[3]) then noctalia.notifyError("Aurora","Could not open «"..action[2].."»") end
   end
  },{ui.glyph({name=action[1],size=if over then 26 else 22,color=if over then text elseif hidden and not selected then "#00000000" else accent})}))
 end
 desktopWidget.render(ui.column({align="center",gap=3},{
  ui.row({gap=5,align="center"},cells),
  ui.label({text=if selected then actions[selected][2] else " ",color=text,fontFamily="Inter",fontSize=14,fontWeight="bold",height=20})
 }))
end
function onCellHover(state,key)
 local i=tonumber(key)
 local before=selected
 if state=="true" then selected=i elseif selected==i then selected=nil end
 if before~=selected then render() end
end
function update()
 local name=string.lower(noctalia.getSetting("theme.custom_palette") or "Thorn")
 if name=="amethyst" then name="static" end
 if lastPalette==name then return end
 if name:match("^[a-z]+$") then
  local raw=noctalia.readFile(home.."/.local/share/aurora-local/"..name.."/colors.json")
  if raw then
   local palette=noctalia.json.decode(raw)
   lastPalette=name
   accent,text,hover=palette[3],palette[7],palette[9]
  end
  local corners={vesper=6,static=2,taiga=14,pulsar=9,thorn=5,octane=3,hadal=14,sirocco=6,malachite=8,venom=2,noir=3,cobalt=1,velvet=16,onyx=5}
  radius=corners[name] or 7
 end
 render()
end
function onConfigChanged() update() end
noctalia.setUpdateInterval(3600000)
