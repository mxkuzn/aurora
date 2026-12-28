local api=noctalia
local n=string.lower(api.getSetting("theme.custom_palette") or "Thorn")
if n=="amethyst" then n="static" end
local allowed={cobalt=true,hadal=true,malachite=true,noir=true,octane=true,onyx=true,pulsar=true,sirocco=true,static=true,taiga=true,thorn=true,velvet=true,venom=true,vesper=true}
if not allowed[n] then n="thorn" end
local c=api.json.decode(api.readFile(api.getenv("HOME").."/.local/share/aurora-local/"..n.."/colors.json") or "[]")
local words={thorn={"Night balances on a quill.","Even silence has thorns.","The raven knows the way home."},static={"Noise has a rhythm of its own.","Tear it down. Another poster waits.","City notes on a ticket stub."},vesper={"An echo lingers in the vaults.","Stained glass holds the last ray.","Stone cools until dawn."},octane={"The straight ends. Hold the line.","Every turn has a temper.","Sunset stains the asphalt."},hadal={"The light runs out before the sea.","The current remembers the shore.","Clocks fall silent in the deep."},pulsar={"An eternity between pulses.","This light has traveled far.","Every orbit has a rhythm."},malachite={"Every stone has a signature.","Veins converge in the light.","Green held still in copper."},noir={"A lit window. End of the reel.","Rain develops the city.","A shadow enters the frame first."},venom={"A signal through the static.","A sting hidden in the pattern.","The soft click of a relay."},taiga={"Snow muffles every step.","Cedars remember last winter.","Beyond the mist, the forest."},sirocco={"The wind redraws the dunes.","Sand has a short memory.","Dust settles on the horizon."},cobalt={"Concrete holds the warmth of day.","A shadow cuts the wall in two.","Blue hour between floors."},velvet={"Neon runs down the glass.","The city slips into velvet.","Violet light under the door."},onyx={"A hairline crack catches light.","Black stone in the palm.","Fire frozen deep inside."}}
local file=(api.getenv("XDG_RUNTIME_DIR") or "").."/aurora-verse-"..n
local i=(tonumber(api.readFile(file) or "0") or 0)%3+1
api.writeFile(file,tostring(i))
local days={"Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"}
api.setUpdateInterval(60000)
function update()
    local day=days[tonumber(api.formatTime("{:%u}")) or 1]
    desktopWidget.render(ui.column({padding=24,gap=8,align="start",fill=c[1],border=c[9],borderWidth=1,radius=18},{
        ui.label({text="W E E K   /   "..api.formatTime("{:%V}").."     +     "..string.upper(n),color=c[3],fontFamily="Inter",fontSize=16,fontWeight="bold"}),
        ui.label({text=day,color=c[3],fontFamily="Inter",fontSize=55,fontWeight="heavy",opacity=0.65}),
        ui.label({text=words[n][i],color=c[7],fontFamily="Inter",fontSize=24})
    }))
end
