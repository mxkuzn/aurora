"""Appearance and small GTK builders shared by Aurora's on-demand panels."""

import os, json
from pathlib import Path
from catalog import catalog

ROOT = Path(__file__).resolve().parent
FONT_DIR = Path("/usr/share/noctalia/assets/fonts")
font_env = os.environ.get("FONTCONFIG_FILE")
if (FONT_DIR / "tabler.json").exists():
    os.environ["FONTCONFIG_FILE"] = str(ROOT / "panel-fonts.conf")
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk as G, Gdk, GdkPixbuf, Pango


def ready():
    if font_env is None:
        os.environ.pop("FONTCONFIG_FILE", None)
    else:
        os.environ["FONTCONFIG_FILE"] = font_env


def mix(x, y, r):
    return "#" + "".join(
        f"{round(a * (1 - r) + b * r):02x}"
        for a, b in zip(bytes.fromhex(x[1:]), bytes.fromhex(y[1:]))
    )


def cls(widget, *names):
    for name in names:
        widget.get_style_context().add_class(name)
    return widget


def pack(parent, child, expand=False):
    parent.pack_start(child, expand, expand, 0)
    return child


def box(gap=8, vertical=False):
    return G.Box(
        orientation=G.Orientation.VERTICAL if vertical else G.Orientation.HORIZONTAL,
        spacing=gap,
    )


def label(text, style="normal", limit=0, center=False):
    item = cls(G.Label(label=text, xalign=0.5 if center else 0), style)
    if limit:
        item.set_ellipsize(Pango.EllipsizeMode.END)
        item.set_max_width_chars(limit)
    return item


def icon(name, size="normal"):
    if name not in glyphs:
        return G.Image.new_from_icon_name(
            "applications-other-symbolic", G.IconSize.BUTTON
        )
    return cls(
        label(chr(int(glyphs[name]["codepoint"][2:], 16)), "symbol", center=True),
        "glyph",
        "i" + size,
    )


def pill(name, text):
    child = box(7)
    pack(child, icon(name, "sm"))
    pack(child, label(text, "buttontext"))
    child.set_halign(G.Align.CENTER)
    return child


def header(root, title, links, close):
    head = pack(root, box(9))
    head.set_valign(G.Align.CENTER)
    im = G.Image.new_from_pixbuf(
        GdkPixbuf.Pixbuf.new_from_file_at_scale(
            str(ROOT / theme / "mark.svg"), 40, 40, True
        )
    )
    pack(head, im)
    col = pack(head, box(0, True), True)
    pack(col, label("AURORA   /   " + theme.upper(), "brand"))
    pack(col, label(title, "head"))
    for name, text, cb in links:
        w = cls(G.Button(), "nav")
        w.add(pill(name, text))
        w.set_valign(G.Align.CENTER)
        w.connect("clicked", lambda _, fn=cb: fn())
        pack(head, w)
    x = cls(G.Button(), "dismiss")
    x.set_valign(G.Align.CENTER)
    x.add(icon("x", "sm"))
    x.set_tooltip_text("Close   ·   Esc")
    x.connect("clicked", lambda *_: close())
    pack(head, x)
    return head


def tile(name, title, hint="", tone="main"):
    child = box(12)
    symbol = cls(icon(name), "well", tone)
    symbol.set_valign(G.Align.CENTER)
    symbol.set_size_request(36, 36)
    pack(child, symbol)
    copy = pack(child, box(2, True), True)
    copy.set_valign(G.Align.CENTER)
    pack(copy, label(title, "title", 30))
    if hint:
        pack(copy, label(hint, "hint", 35))
    return child


def groups(root, sections, make):
    wrap = pack(root, box(14))
    wrap.set_homogeneous(True)
    for i, (caption, actions) in enumerate(sections):
        col = pack(wrap, box(8, True), True)
        pack(col, label(caption, "section"))
        surface = cls(pack(col, box(1, True), True), "surface")
        for title, hint, glyph, action in actions:
            line = tile(glyph, title, hint, "main" if i == 0 else "alt")
            pack(surface, cls(make(line, action), "item"), True)


def photo(path, width, height):
    item = cls(box(), "photo")
    item.set_size_request(width, height)
    css = G.CssProvider()
    css.load_from_data(
        (
            '.photo { background-image:url("'
            + Path(path).absolute().as_uri()
            + '");background-size:cover;background-position:center;background-repeat:no-repeat;border-radius:12px; }'
        ).encode()
    )
    item.get_style_context().add_provider(css, 1000)
    return item


def palette_strip(colors):
    strip = box(5)
    strip.set_valign(G.Align.CENTER)
    for color in colors:
        dot = label("", "swatch", center=True)
        dot.set_markup('<span foreground="' + color + '">●</span>')
        pack(strip, dot)
    return strip


def mount(win, name, fullscreen=False):
    global theme, glyphs, colors
    theme = name
    glyphs = (
        json.loads((FONT_DIR / "tabler.json").read_text())
        if (FONT_DIR / "tabler.json").exists()
        else {}
    )
    colors = json.loads((ROOT / name / "colors.json").read_text())
    bg, panel, a, b, c, red, fg, sub, line, hi, ink = colors
    visual = win.get_screen().get_rgba_visual()
    if visual:
        win.set_visual(visual)
    cls(win, "aurora")
    if fullscreen:
        cls(win, "screen")
    curve = 12 + catalog[name][1] // 3
    outer = curve + 11
    base = mix(bg, panel, 0.25)
    top = mix(base, a, 0.072)
    bottom = mix(base, panel, 0.08)
    soft = mix(base, fg, 0.058)
    muted = mix(sub, fg, 0.12)
    accent = mix(a, fg, 0.15)
    second = mix(b, fg, 0.27)
    css = G.CssProvider()
    css.load_from_data(
        f"""
    .aurora, .aurora * {{
        font-family:"Adwaita Sans","Noto Sans"; color:{fg}; font-size:14px;
        text-shadow:none; box-shadow:none; -gtk-icon-shadow:none;
    }}
    .aurora {{
        background-color:transparent;
        background-image:linear-gradient(148deg,alpha({top},.987),alpha({base},.981) 52%,alpha({bottom},.987));
        border:1px solid alpha({a},.27); border-radius:{outer}px;
    }}
    .aurora.screen {{background:alpha({bg},.74); border:none; border-radius:0;}}
    .aurora .dialog {{background:linear-gradient(150deg,{top},{base} 66%);border:1px solid alpha({a},.24);border-radius:{outer}px;padding:22px;}}
    .aurora button,.aurora entry,.aurora textview,.aurora combobox button {{
        background-image:none; background-color:alpha({fg},.055);
        outline-offset:-3px;outline-color:alpha({a},.9);outline-width:2px;outline-style:solid;
        min-width:16px;min-height:20px; padding:9px 14px; border:1px solid transparent;
        border-radius:{curve}px; transition:background-color 115ms ease-out,border-color 115ms ease-out;
    }}
    .aurora button:hover,.aurora row:hover {{background-color:alpha({a},.14);}}
    .aurora button:active {{background-color:alpha({a},.24);}}
    .aurora entry {{background-color:alpha({ink},.54);border-color:alpha({fg},.12);caret-color:{accent};}}
    .aurora entry:focus,.aurora textview:focus {{border-color:alpha({a},.62);}}
    .aurora textview text {{background-color:transparent;font-size:15px;}}
    .aurora selection {{background-color:{a};color:{ink};}}
    .aurora .head {{font-size:24px;font-weight:700;letter-spacing:-.7px;}}
    .aurora .title {{font-size:15px;font-weight:600;letter-spacing:-.18px;}}
    .aurora .buttontext {{font-size:13px;font-weight:600;}}
    .aurora .brand {{font-size:10px;font-weight:700;letter-spacing:1.55px;color:{accent};}}
    .aurora .section,.aurora .tag,.aurora .badge {{font-size:11px;font-weight:700;letter-spacing:1.15px;color:{accent};}}
    .aurora .section {{margin-left:11px;color:{muted};}}
    .aurora .dim,.aurora .muted,.aurora .hint {{font-size:13px;font-weight:400;color:{muted};}}
    .aurora .key {{font:600 13px "JetBrainsMono Nerd Font";color:{accent};}}
    .aurora .lit,.aurora .accent,.aurora .detail {{font-weight:600;color:{accent};}}
    .aurora .hero {{font-size:30px;color:{second};}}
    .aurora .glyph {{font:normal 21px "noctalia-tabler-icons"; color:{accent};}}
    .aurora .ism {{font-size:17px;}}
    .aurora .ilg {{font-size:27px;}}
    .aurora .well {{background:alpha({a},.105);border-radius:{curve - 1}px;}}
    .aurora .alt {{background:alpha({b},.105);color:{second};}}
    .aurora .swatch {{font-size:15px;}}
    .aurora .surface {{background:alpha({fg},.039);border-radius:{curve + 6}px;padding:6px;}}
    .aurora button.item {{background:transparent;padding:9px 12px;border:0;}}
    .aurora button.item:hover {{background-color:alpha({a},.115);}}
    .aurora button.item:active {{background-color:alpha({a},.20);}}
    .aurora button.item:hover .title {{color:{accent};}}
    .aurora button.nav,.aurora button.dismiss {{background:alpha({fg},.065);border-radius:24px;padding:7px 13px;}}
    .aurora button.dismiss {{padding:0;min-width:34px;min-height:34px;}}
    .aurora .dismiss .glyph {{color:{muted};}}
    .aurora button.nav:hover {{background:alpha({a},.17);}}
    .aurora button.dismiss:hover {{background:alpha({red},.19);}}
    .aurora button.dismiss:hover .glyph,.aurora .danger label {{color:{red};}}
    .aurora .rail {{background:alpha({ink},.45);border-radius:22px;padding:4px;}}
    .aurora .rail button {{background:transparent;border-radius:20px;padding:6px 12px;}}
    .aurora .rail button:hover {{background:alpha({fg},.085);}}
    .aurora button.focus,.aurora button.selected,.aurora .rail button.focus,.aurora button.current {{
        background-color:alpha({a},.17);border-color:alpha({a},.26);
    }}
    .aurora button.focus label,.aurora button.selected label {{color:{accent};font-weight:600;}}
    .aurora .rail button.focus {{background:{a};}}
    .aurora .rail button.focus label {{color:{ink};}}
    .aurora button.index {{padding:7px 4px;min-width:21px;border-radius:20px;}}
    .aurora button.card {{border-radius:{curve + 5}px;padding:9px;}}
    .aurora button.card:hover {{border-color:alpha({a},.56);}}
    .aurora button.current {{border-color:{a};}}
    .aurora .pill {{background:alpha({fg},.05);border-radius:{curve + 3}px;padding:13px;}}
    .aurora button.close {{padding:5px 10px;border-radius:20px;}}
    .aurora button.day {{padding:4px 6px;min-width:30px;min-height:23px;background:transparent;border-radius:17px;}}
    .aurora button.day:hover {{background:alpha({a},.14);}}
    .aurora button.day.selected {{background:{a};}}
    .aurora button.day.selected label {{color:{ink};font-weight:bold;}}
    .aurora button.node {{background:{soft};padding:4px 2px;border-radius:22px;border:1px solid alpha({a},.14);}}
    .aurora button.node:hover,.aurora button.shortcut:hover {{background:alpha({a},.18);border-color:alpha({a},.4);}}
    .aurora button.shortcut {{padding:13px 10px;border-radius:{curve + 4}px;}}
    .aurora button.node .normal,.aurora button.shortcut .normal {{font-weight:600;font-size:13px;}}
    .aurora separator {{background:alpha({fg},.10);min-height:1px;}}
    .aurora scrollbar,.aurora trough,.aurora list,.aurora viewport,.aurora row {{background:transparent;border:0;}}
    .aurora row {{border-radius:9px;padding:2px 6px;}}
    .aurora scrollbar slider {{background:alpha({a},.32);border-radius:8px;min-width:4px;min-height:6px;border:0;}}
    .aurora .drop {{border:1px dashed alpha({a},.34);border-radius:{curve}px;background:alpha({a},.035);padding:10px;}}
    """.encode()
    )
    G.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, 960)
