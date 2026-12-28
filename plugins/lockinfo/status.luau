local api = noctalia
local base = api.getenv("HOME").."/.local/share/aurora-local/"
local theme = string.lower(api.getSetting("theme.custom_palette") or "Thorn")
if theme == "amethyst" then theme="static" end
local allowed={cobalt=true,hadal=true,malachite=true,noir=true,octane=true,onyx=true,pulsar=true,sirocco=true,static=true,taiga=true,thorn=true,velvet=true,venom=true,vesper=true}
if not allowed[theme] then theme="thorn" end
local c = api.json.decode(api.readFile(base..theme.."/colors.json") or "[]")
local run = api.getenv("XDG_RUNTIME_DIR") or ""
local function read(path)
    local raw = api.readFile(path) or ""
    return raw:match("^%S+") or ""
end
local paused, gpuActive = false, false
local last, extra = -31000, {vpn="—",bt="—"}
local function gpu(enable)
    if gpuActive ~= enable then
        api.setGpuMonitoring(enable)
        gpuActive=enable
    end
end
local function rate(n)
    if not n then return "—" end
    if n >= 1048576 then return string.format("%.1f MiB/s",n/1048576) end
    return string.format("%.0f KiB/s",n/1024)
end
local function field(icon, title, value, warn)
    local ink = if warn then c[6] else c[3]
    return ui.column({width=203,gap=5,align="center"},{
        ui.row({align="center",gap=7},{ui.glyph({name=icon,size=19,color=ink}),
            ui.label({text=title,fontSize=15,fontFamily="Inter",fontWeight="bold",color=ink})}),
        ui.label({text=value,fontSize=23,fontFamily="Inter",fontWeight="bold",color=if warn then c[6] else c[7]})
    })
end
local function row(children)
    return ui.row({align="center",gap=8,padding=16,fill=c[1],radius=16,border=c[9],borderWidth=1},children)
end
function update()
    if paused then return end
    local now = api.nowMs()
    if now-last>=30000 then
        last=now
        api.runAsync({"/usr/bin/python","-I",base.."lock-status.py"},function(res)
            if res.exitCode==0 and res.stdout~="" then extra=api.json.decode(res.stdout) end
        end,4000)
    end
    gpu(read("/sys/class/drm/card0/device/power/runtime_status")=="active")
    local stats=api.systemStats() or {}
    local g=if gpuActive then stats.gpu or {} else {}
    local net=stats.net or {}
    local disk=api.diskStats("/")
    local free=if disk and disk.availableBytes then disk.availableBytes/1073741824 else nil
    local cap=tonumber(read("/sys/class/power_supply/BAT0/capacity"))
    local power=read("/sys/class/power_supply/ADP1/online")=="1"
    local status=read("/sys/class/power_supply/BAT0/status")
    local pct=if cap then tostring(cap).."%" else "—"
    local mins=math.floor((tonumber(read("/proc/uptime")) or 0)/60)
    local speed=if g.usagePercent then string.format("%.0f%%",g.usagePercent) else "—"
    local vram=if g.vramUsedBytes then string.format("%.1f GiB",g.vramUsedBytes/1073741824) else "—"
    local alerts=read(run.."/aurora-notices/count")
    desktopWidget.render(ui.column({gap=9},{
        row({field("cpu","GPU",speed), field("device-desktop","VRAM",vram),
            field("database","SSD  ·  FREE",if free then string.format("%.1f GiB",free) else "—",free and free<20),
            field("bolt",if status=="Charging" then "CHARGING" elseif power then "AC POWER" else "BATTERY",pct,cap and cap<20 and not power),
            field("clock","UPTIME",string.format("%d h %02d m",math.floor(mins/60),mins%60))}),
        row({field("arrow-down","DOWNLOAD",rate(net.rxBytesPerSec)),field("arrow-up","UPLOAD",rate(net.txBytesPerSec)),
            field("shield","VPN",extra.vpn),field("bluetooth","BLUETOOTH",extra.bt),
            field("bell","WHILE LOCKED",if alerts~="" then alerts else "—")})
    }))
end
function onExit() gpu(false) end
api.setUpdateInterval(5000)
api.idle.watch(300,function(idle)
    paused=idle
    api.setUpdateInterval(if idle then 60000 else 5000)
    if idle then gpu(false) else update() end
end)
