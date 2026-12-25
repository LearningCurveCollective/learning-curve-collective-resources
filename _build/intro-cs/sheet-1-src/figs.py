"""figs.py: the twelve small drawings on the summary tab of Intro to CS 1.

Each drawing is an inline SVG on a 220 x 150 canvas, drawn from scratch for this sheet.
assemble.py puts FIGS[name] wherever a template says [[FIG:name]].
"""
G = '#21442B'      # dark green
GL = '#39864E'     # light green
GOLD = '#DDA25E'
COP = '#BC6C26'
BR = '#42260D'
BA = '#8B5E3C'
PALE = '#F5E4CC'
GF = 'rgba(33,68,43,0.10)'
GREY = '#9A9A9A'


def svg(body):
    return '<svg viewBox="0 0 220 150" role="img" aria-hidden="true">' + body + '</svg>'


def rect(x, y, w, h, fill='#fff', stroke=G, sw=1.5, rx=6, dash=None):
    d = ' stroke-dasharray="%s"' % dash if dash else ''
    return '<rect x="%g" y="%g" width="%g" height="%g" rx="%g" fill="%s" stroke="%s" stroke-width="%g"%s/>' % (x, y, w, h, rx, fill, stroke, sw, d)


def text(x, y, s, size=8, fill=BR, weight=None, anchor='middle', italic=False):
    w = ' font-weight="%s"' % weight if weight else ''
    it = ' font-style="italic"' if italic else ''
    return '<text x="%g" y="%g" font-size="%g" text-anchor="%s" fill="%s"%s%s>%s</text>' % (x, y, size, anchor, fill, w, it, s)


def line(x1, y1, x2, y2, stroke=G, sw=1.5, dash=None):
    d = ' stroke-dasharray="%s"' % dash if dash else ''
    return '<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="%g"%s/>' % (x1, y1, x2, y2, stroke, sw, d)


def arrow(x1, y1, x2, y2, stroke=COP, sw=1.6):
    """A straight arrow with a small head at (x2, y2)."""
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    h = 5.5
    ax = x2 - h * math.cos(ang - 0.45)
    ay = y2 - h * math.sin(ang - 0.45)
    bx = x2 - h * math.cos(ang + 0.45)
    by = y2 - h * math.sin(ang + 0.45)
    return (line(x1, y1, x2, y2, stroke, sw) +
            '<path d="M%.1f %.1f L%g %g L%.1f %.1f" fill="none" stroke="%s" stroke-width="%g" stroke-linecap="round" stroke-linejoin="round"/>' % (ax, ay, x2, y2, bx, by, stroke, sw))


def chip(cx, cy, s=26, stroke=G, fill='#fff'):
    """A small processor chip: a square with pins."""
    o = rect(cx - s / 2, cy - s / 2, s, s, fill, stroke, 1.5, 3)
    o += rect(cx - s / 4, cy - s / 4, s / 2, s / 2, GF, stroke, 1, 2)
    for i in (-1, 0, 1):
        d = i * s / 4
        o += line(cx + d, cy - s / 2 - 4, cx + d, cy - s / 2, stroke, 1.2)
        o += line(cx + d, cy + s / 2, cx + d, cy + s / 2 + 4, stroke, 1.2)
        o += line(cx - s / 2 - 4, cy + d, cx - s / 2, cy + d, stroke, 1.2)
        o += line(cx + s / 2, cy + d, cx + s / 2 + 4, cy + d, stroke, 1.2)
    return o


FIGS = {}

# 1. hardware and software
b = rect(10, 22, 92, 92, '#fff', G) + chip(56, 58, 30)
b += text(56, 100, 'Hardware', 9.5, G, 700) + text(56, 130, 'parts you can touch', 7.5, BA)
b += rect(118, 22, 92, 92, PALE, GOLD)
for i, w in enumerate((56, 40, 62, 34, 50)):
    b += line(130, 38 + i * 10, 130 + w, 38 + i * 10, BA, 2)
b += text(164, 100, 'Software', 9.5, BA, 700) + text(164, 130, 'instructions to follow', 7.5, BA)
FIGS['hwsw'] = svg(b)

# 2. three jobs
b = ''
for i, (name, a, c) in enumerate((('Process', 'processor', G), ('Remember', 'memory, storage', BA), ('Communicate', 'input, output', COP))):
    x = 6 + i * 71
    b += rect(x, 34, 66, 62, '#fff' if i != 1 else PALE, c)
    b += text(x + 33, 60, name, 8.3, c, 700) + text(x + 33, 76, a, 7.2, BR)
b += text(110, 20, 'A computer does three jobs', 8.5, G, 700)
b += text(110, 122, 'laptop, phone, microwave, car', 7.8, BA, None, 'middle', True)
FIGS['jobs'] = svg(b)

# 3. memory against storage
b = rect(10, 16, 94, 84, '#fff', G) + text(57, 34, 'Memory (RAM)', 9, G, 700)
b += text(57, 52, 'fast', 8) + text(57, 65, 'smaller', 8) + text(57, 78, 'cleared when', 8) + text(57, 90, 'the power goes', 8)
b += rect(116, 16, 94, 84, PALE, BA) + text(163, 34, 'Storage (drive)', 9, BA, 700)
b += text(163, 52, 'slower', 8) + text(163, 65, 'larger', 8) + text(163, 78, 'keeps its data', 8) + text(163, 90, 'without power', 8)
b += text(57, 122, 'where work happens', 7.8, G, None, 'middle', True) + text(163, 122, 'where things are kept', 7.8, BA, None, 'middle', True)
FIGS['memstore'] = svg(b)

# 4. the working rule: copies up and down
b = rect(8, 14, 62, 44, '#fff', G) + text(39, 33, 'Processor', 8.5, G, 700) + text(39, 46, 'does the work', 7)
b += rect(108, 14, 104, 44, '#fff', G) + text(160, 33, 'Memory', 8.5, G, 700) + text(160, 46, 'what is in use now', 7)
b += arrow(72, 30, 105, 30, G) + arrow(105, 42, 72, 42, G)
b += rect(108, 96, 104, 44, PALE, BA) + text(160, 115, 'Storage', 8.5, BA, 700) + text(160, 128, 'what is kept', 7)
b += arrow(138, 94, 138, 61, COP) + arrow(182, 60, 182, 93, COP)
b += text(132, 81, 'launch, open', 7.2, COP, 700, 'end') + text(188, 81, 'save', 7.2, COP, 700, 'start')
b += text(39, 96, 'The processor', 7.2, BA, None, 'middle', True) + text(39, 107, 'reaches memory,', 7.2, BA, None, 'middle', True) + text(39, 118, 'not the drive.', 7.2, BA, None, 'middle', True)
FIGS['rule'] = svg(b)

# 5. sleep, hibernate, shut down
b = ''
cols = (('Sleep', 'memory stays', 'powered', G, '#fff'), ('Hibernate', 'memory copied', 'to the drive', BA, PALE), ('Shut down', 'memory', 'cleared', COP, '#fff'))
for i, (name, l1, l2, c, f) in enumerate(cols):
    x = 8 + i * 70
    b += rect(x, 22, 64, 70, f, c) + text(x + 32, 42, name, 9, c, 700) + text(x + 32, 62, l1, 7.4) + text(x + 32, 74, l2, 7.4)
b += text(40, 108, 'quick to wake', 7.4, G, None, 'middle', True) + text(110, 108, 'safe with no power', 7.4, BA, None, 'middle', True) + text(180, 108, 'a fresh start', 7.4, COP, None, 'middle', True)
b += text(110, 132, 'Saved files survive all three.', 8, BR, 700)
FIGS['sleep'] = svg(b)

# 6. the cycle
b = ''
pts = ((110, 26, 'Fetch', 'get the next instruction'), (172, 104, 'Decode', 'work out what it asks'), (48, 104, 'Execute', 'do it'))
for (x, y, name, sub) in pts:
    b += rect(x - 36, y - 13, 72, 26, '#fff', G) + text(x, y + 3.5, name, 9.5, G, 700)
b += arrow(146, 40, 168, 88, COP) + arrow(134, 104, 86, 104, COP) + arrow(52, 88, 76, 40, COP)
b += text(110, 72, 'billions of times', 7.6, BA, None, 'middle', True) + text(110, 83, 'each second', 7.6, BA, None, 'middle', True)
b += text(110, 138, 'one small step at a time', 8, BR, 700)
FIGS['cycle'] = svg(b)

# 7. cores: the bars flatten (the video export: 2 minutes cannot be split)
b = line(28, 118, 212, 118, BR, 1.2) + line(28, 14, 28, 118, BR, 1.2)
import facts
times = [facts.job_time('video', n) for n in facts.CORES]
labels = [str(n) for n in facts.CORES]
for i, (t, lab) in enumerate(zip(times, labels)):
    x = 40 + i * 35
    h = t * 12
    b += '<rect x="%g" y="%g" width="22" height="%g" fill="%s"/>' % (x, 118 - h, h, GL if i else G)
    b += text(x + 11, 130, lab, 8, BR, 700)
floor = facts.JOBS['video']['serial'] * 12
b += line(28, 118 - floor, 212, 118 - floor, COP, 1.3, '4 3')
b += text(212, 52, '2 minutes', 7.2, COP, 700, 'end') + text(212, 62, 'cannot be split', 7.2, COP, 700, 'end') + arrow(206, 66, 206, 116 - floor, COP, 1.2)
b += text(120, 144, 'cores', 8, BA) + text(14, 20, 'time', 7.5, BA)
FIGS['cores'] = svg(b)

# 8. a few general cores, thousands of simple ones
b = text(52, 18, 'Processor', 8.5, G, 700) + text(162, 18, 'Graphics chip', 8.5, COP, 700)
for r in range(2):
    for c in range(2):
        b += rect(18 + c * 36, 28 + r * 36, 30, 30, GF, G, 1.4, 4)
for r in range(9):
    for c in range(12):
        b += '<rect x="%g" y="%g" width="6" height="6" rx="1" fill="%s"/>' % (114 + c * 8, 28 + r * 8, GOLD if (r + c) % 3 else COP)
b += text(52, 118, 'a few cores,', 7.6) + text(52, 129, 'each on its own task', 7.6)
b += text(162, 118, 'thousands of small cores,', 7.6) + text(162, 129, 'all doing the same step', 7.6)
FIGS['gpu'] = svg(b)

# 9. the ladder
b = ''
steps = (('Cache', 30, G), ('Memory', 60, GL), ('SSD', 96, GOLD), ('Hard drive', 132, BA))
for i, (name, w, c) in enumerate(steps):
    y = 14 + i * 26
    b += '<rect x="%g" y="%g" width="%g" height="20" rx="4" fill="%s"/>' % (86 - w / 2 + 24, y, w, c)
    b += text(110, y + 13.5, name, 8, '#fff' if i != 2 else BR, 700)
b += arrow(16, 112, 16, 18, G) + arrow(204, 18, 204, 112, BA)
b += text(110, 132, 'up: faster, costs more per gigabyte', 7.4, G, 700)
b += text(110, 143, 'down: slower, cheaper, much larger', 7.4, BA, 700)
FIGS['ladder'] = svg(b)

# 10. borrowing the drive
b = rect(8, 14, 88, 100, '#fff', G) + text(52, 28, 'Memory', 8.5, G, 700)
for i, n in enumerate(('browser', 'chat', 'music')):
    b += rect(18, 36 + i * 24, 68, 18, GF, G, 1.1, 4) + text(52, 48.5 + i * 24, n, 7.6, G, 700)
b += rect(124, 14, 88, 100, PALE, BA) + text(168, 28, 'Drive', 8.5, BA, 700)
b += rect(134, 36, 68, 42, '#fff', COP, 1.2, 4, '4 3') + text(168, 50, 'swap space', 7.2, COP, 700) + text(168, 68, 'idle app', 7.6, BA, 700)
b += text(168, 98, 'files, apps', 7.4, BA)
b += arrow(98, 48, 131, 48, COP) + arrow(131, 66, 98, 66, COP)
b += text(110, 132, 'Idle apps wait on the drive.', 7.8, BR, 700) + text(110, 143, 'Fetching one back is slow.', 7.4, BA, None, 'middle', True)
FIGS['swap'] = svg(b)

# 11. an embedded computer
b = rect(46, 26, 128, 82, '#fff', BA, 1.6, 10) + chip(110, 62, 26)
b += text(110, 98, 'small computer inside', 7.4, BA, None, 'middle', True)
b += arrow(8, 50, 44, 50, G) + arrow(8, 80, 44, 80, G)
b += text(26, 43, 'sensor', 7.2, G, 700) + text(26, 73, 'keypad', 7.2, G, 700)
b += arrow(176, 50, 212, 50, COP) + arrow(176, 80, 212, 80, COP)
b += text(194, 43, 'heater', 7.2, COP, 700) + text(194, 73, 'beeper', 7.2, COP, 700)
b += text(110, 16, 'No screen or keyboard needed', 8.2, BR, 700)
b += text(110, 126, 'input in, signals out', 7.8, BA) + text(110, 140, 'the most common kind of computer', 7.4, G, 700)
FIGS['embedded'] = svg(b)

# 12. reading a listing
b = rect(8, 10, 204, 130, '#fff', BA, 1.4, 8)
rows = (('8-core processor', 'processing', G), ('16 GB memory', 'memory', GL), ('512 GB SSD', 'storage', BA), ('14-inch display', 'output', COP))
for i, (spec, tag, c) in enumerate(rows):
    y = 30 + i * 28
    b += text(18, y + 3, spec, 8.4, BR, 700, 'start')
    b += '<rect x="138" y="%g" width="64" height="16" rx="8" fill="%s"/>' % (y - 8, c)
    b += text(170, y + 3, tag, 7.6, '#fff', 700)
    if i < 3:
        b += line(18, y + 14, 202, y + 14, '#E2E2E2', 1)
FIGS['listing'] = svg(b)

if __name__ == '__main__':
    import sys
    out = ['<html><body style="background:#eee;font-family:Inter,sans-serif">']
    for k, v in FIGS.items():
        out.append('<div style="display:inline-block;width:330px;margin:6px;background:#fff"><div>%s</div>%s</div>' % (k, v))
    open(sys.argv[1] if len(sys.argv) > 1 else '/tmp/figs.html', 'w').write('\n'.join(out))
