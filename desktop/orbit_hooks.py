import re, time


def shade(scene):
    hour = time.localtime().tm_hour
    phase = (
        "dawn"
        if 6 <= hour < 9
        else "day"
        if 9 <= hour < 18
        else "dusk"
        if 18 <= hour < 22
        else "night"
    )
    return scene.replace('/crest.svg"', "/orbit-" + phase + '.svg"')


def btop(text, name, index):
    for key, setting in [
        ("proc_left", index in (0, 4, 8, 11)),
        ("cpu_bottom", index in (3, 7, 10, 12)),
        ("mem_below_net", index % 2 == 1),
        ("graph_symbol", '"' + ("braille", "block", "braille")[index % 3] + '"'),
    ]:
        text = re.sub("(?m)^" + key + r" *=.*", key + " = " + str(setting), text)
    return text
