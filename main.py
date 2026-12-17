# Robot Baking Image -- a pairwise picture-judge entry.
#
# Draft notes for this exact scene, written before the drawing:
# 1. One comic idea only: a tiny robot lifts a loaf bigger than
#    itself overhead like a trophy, and the loaf is winning.
# 2. The sourdough must be hilariously lopsided, so its left dome
#    towers while the right end droops into a thin, sad tail.
# 3. Proud bearing sells the joke: arms stretched straight up,
#    chest out, chin high, eyes rolled up toward the bread.
# 4. Earnest, not cool: huge round eyes, open smile, blush, and
#    a chef hat squashed sideways by effort and flour.
# 5. Flour dust is evidence of work, so it lands on the hat, one
#    cheek, both shoulders, the apron, the books and the floor.
# 6. Tiny needs a measuring stick: the robot stands on a stack
#    of three cookbooks and still barely reaches loaf height.
# 7. Kitchen context stays to three props: a glowing oven, a
#    flour sack and a mixing bowl, all pushed to the edges.
# 8. Wobble arcs and flour puffs at both loaf ends give the
#    still picture a moment of comedic timing, mid-teeter.
# 9. A small floor sign reading FIRST LOAF! is the second beat;
#    it explains the pride without a speech bubble shouting.
# 10. Palette: cream wall, mint robot, coral apron, golden loaf.
#     Warm bread against cool metal separates hero from prize.
# 11. Every major shape gets a thick dark-brown outline so the
#     silhouette survives shrinking to judging size.
# 12. No image library, no asset files: shapes are filled by
#     hand on a raw pixel buffer and the PNG is assembled chunk
#     by chunk, so one main.py is the whole self-contained entry.
# 13. Offsets for flour and sparkles are fixed, never random;
#     the graded picture must be identical on every run.
# 14. The gate wants exactly 1024 by 1024 and at most 1 MiB;
#     flat cartoon colour compresses far below that ceiling.
#
# Revision notes after the first full render, kept with the
# entry because each fix protects a judging criterion:
# - The first loaf read as a flat cap: its underside was one
#   straight shelf, so the bottom edge now bulges downward in
#   the middle and the whole loaf gains bread-like weight.
# - Scoring slashes were thin sticks lying on the crust; they
#   are now shorter and much thicker, pale crumb inside a dark
#   groove, so they read as cuts rather than dropped utensils.
# - Two outlined bubble circles on the crust looked like eyes
#   and gave the loaf a face it never asked for; they are gone.
# - White flour ovals on top resembled fried eggs. Smaller,
#   cream-toned dusting patches keep the banneton story
#   without turning breakfast into a second breakfast.
# - The arms hid behind the wide head, leaving two hands that
#   looked like ears stuck to the loaf. Both arms now travel
#   outside the head's silhouette, elbows clear of the cheeks,
#   so the lift reads as effort from shoulder to fingertip.
# - The mouth had a pale horizontal bar across it, an artefact
#   of covering the top of an ellipse; it read as a nose. The
#   smile is now an honest arc with a small tongue under it.
# - The flour sack's label lost letters behind the bowl spoon
#   and its dough blob. The label moved up, the spoon shrank,
#   and FLOUR now survives at thumbnail size.
# - The chef hat stays squashed, deliberately: a neat tall hat
#   would deny the struggle, while the tilted band and floury
#   lobes say this baker has been through something.
# - Nothing else moved. The oven glow, cookbook podium, sign
#   and sparkles already did their jobs in the first render,
#   and restraint is part of visual clarity.
import math
import os
import struct
import zlib

# Canvas geometry fixed by the gate: square, 1024 on a side.
W = H = 1024
# One flat RGB buffer, three bytes per pixel, row-major.
px = bytearray(W * H * 3)

# Palette named by role, so the scene code reads like a sketch.
INK = (74, 44, 30)           # warm brown outline, softer than black
WALL_TOP = (255, 238, 205)   # cream kitchen wall, upper light
WALL_LOW = (250, 214, 168)   # deeper cream toward the counter
TILE = (238, 196, 152)       # faint tile seams on the wall
FLOOR = (178, 116, 72)       # honey floorboards
FLOOR_DARK = (148, 90, 52)   # plank seams and floor shadow
MINT = (168, 216, 200)       # robot shell, main tone
MINT_LIGHT = (210, 240, 226)  # robot face and belly highlight
MINT_DARK = (110, 168, 152)  # robot joints, ears, shadow side
STEEL = (150, 164, 170)      # arms, antenna, oven trim
CORAL = (238, 110, 92)       # apron, the warm accent on the robot
CORAL_DARK = (205, 82, 68)   # apron pocket and strap shading
CREAM = (255, 248, 232)      # chef hat, sign, flour sack cloth
FLOUR = (255, 253, 248)      # loose flour, near white
FLOUR_SHADE = (232, 222, 204)  # flour shadow lobes
CRUST = (205, 132, 56)       # sourdough crust, main golden tone
CRUST_DARK = (166, 96, 38)   # crust underside and drooping tail
CRUST_LIGHT = (242, 186, 104)  # crust top catching the light
CRUMB = (250, 222, 168)      # pale scoring slashes on the crust
EYE = (44, 52, 58)           # pupils and mouth interior
BLUSH = (248, 166, 148)      # cheek blush, kept gentle
OVEN = (74, 96, 104)         # oven body, cool against warm wall
OVEN_GLOW = (255, 166, 66)   # oven window glow
TEAL = (52, 128, 128)        # cookbook and bowl accent
PLUM = (128, 74, 104)        # second cookbook spine
GOLD = (246, 196, 84)        # sparkles and sign lettering trim
RED = (190, 62, 52)          # FIRST LOAF lettering


def span(y, x0, x1, c):
    # Fill one horizontal run, clipped to the canvas both sides.
    # Slice assignment writes the whole run in one operation,
    # which keeps pure-Python drawing fast enough for 1024 rows.
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    # Axis-aligned rectangle: walls, planks, book pages, straps.
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, c)


def ellipse(cx, cy, rx, ry, c, ow=0):
    # Filled ellipse solved row by row from the circle equation.
    # An outline is a larger ink ellipse drawn underneath first,
    # which keeps the edge smooth without any stroke mathematics.
    if ow:
        ellipse(cx, cy, rx + ow, ry + ow, INK)
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, c)


def circle(cx, cy, r, c, ow=0):
    # A circle is an ellipse that has committed to one radius.
    ellipse(cx, cy, r, r, c, ow)


def rrect(x0, y0, x1, y1, r, c, ow=0):
    # Rounded rectangle for oven, books, apron and the sign.
    # Near the ends each row insets along the corner circle;
    # through the straight middle stretch the inset is zero.
    if ow:
        rrect(x0 - ow, y0 - ow, x1 + ow, y1 + ow, r + ow, INK)
    for y in range(int(y0), int(y1) + 1):
        if y < y0 + r:
            dy = y0 + r - y
        elif y > y1 - r:
            dy = y - (y1 - r)
        else:
            dy = 0
        inset = r - math.sqrt(max(0, r * r - dy * dy)) if dy else 0
        span(y, x0 + inset, x1 - inset, c)


def line(x0, y0, x1, y1, c, w=7):
    # Thick line with round caps: stamp discs along the segment.
    # The step stays under the radius so no gaps can appear.
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(2, int(dist / max(2, w / 3)))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, c)


def poly(pts, c, ow=0):
    # Filled polygon by scanline even-odd crossings. This is the
    # workhorse for the lopsided loaf, whose outline no ellipse
    # could honestly describe: dome, sag and drooping tail.
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % len(pts)]
            if (ay <= y < by) or (by <= y < ay):
                nodes.append(ax + (y - ay) * (bx - ax) / (by - ay))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, nodes[i], nodes[i + 1], c)
    if ow:
        # Stroke after filling so the edge sits on top of fill.
        for i in range(len(pts)):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % len(pts)]
            line(ax, ay, bx, by, INK, ow)


def arc(cx, cy, r, a0, a1, c, w=7):
    # Circular arc in degrees, for wobble marks and the smile.
    # Screen coordinates: 0 degrees is right, 90 is down.
    steps = max(8, int(abs(a1 - a0) * r / 180))
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        circle(cx + r * math.cos(a), cy + r * math.sin(a), w / 2, c)


# Hand-defined 5x7 bitmap font, only the glyphs this picture
# needs: FIRST LOAF! for the sign, FLOUR for the sack.
# Each string is seven rows of five bits, read top to bottom.
FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "I": "11111 00100 00100 00100 00100 00100 11111",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "!": "00100 00100 00100 00100 00100 00000 00100",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}


def text_width(s, scale):
    # Six units per glyph: five of ink, one of breathing room,
    # minus the trailing gap after the final character.
    return len(s) * 6 * scale - scale


def text(cx, y, s, scale, c):
    # Draw a string centred on cx with its top edge at y.
    # Each set bit becomes a scale-by-scale block of colour.
    x = cx - text_width(s, scale) // 2
    for ch in s:
        rows = FONT[ch].split()
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    rect(x + rx * scale, y + ry * scale,
                         x + (rx + 1) * scale - 1,
                         y + (ry + 1) * scale - 1, c)
        x += 6 * scale


def flour_puff(cx, cy, s):
    # One cluster of loose flour: overlapping soft lobes.
    # Shade lobes go down first, slightly low, then bright lobes
    # on top, so each puff has a hint of roundness and weight.
    # Fixed offsets, not random: identical picture every run.
    lobes = [(-0.9, 0.25, 0.6), (-0.35, -0.3, 0.78),
             (0.35, -0.35, 0.85), (0.95, 0.2, 0.58),
             (0.0, 0.35, 0.8), (-0.55, 0.55, 0.52),
             (0.6, 0.55, 0.55)]
    for ox, oy, r in lobes:
        circle(cx + ox * s, cy + oy * s + s * 0.14, r * s,
               FLOUR_SHADE)
    for ox, oy, r in lobes:
        circle(cx + ox * s, cy + oy * s, r * s, FLOUR)


def sparkle(cx, cy, s, c=GOLD):
    # Four-point star: two tapered diamonds crossing. Pride
    # sparkles around the loaf say "ta-da" without any words.
    poly([(cx, cy - s), (cx + s * 0.22, cy - s * 0.22),
          (cx + s, cy), (cx + s * 0.22, cy + s * 0.22),
          (cx, cy + s), (cx - s * 0.22, cy + s * 0.22),
          (cx - s, cy), (cx - s * 0.22, cy - s * 0.22)], c)


# ------------------------------------------------------------------
# Room: cream tiled wall, honey floor. Kept flat and warm so
# the mint robot and golden loaf carry all the contrast.
# ------------------------------------------------------------------
for y in range(0, 780):
    # Gentle two-stop gradient down the wall, band by band.
    t = y / 780
    c = tuple(int(WALL_TOP[i] + (WALL_LOW[i] - WALL_TOP[i]) * t)
              for i in range(3))
    span(y, 0, W - 1, c)
# Faint tile seams: enough to say kitchen, never enough to
# compete with the robot. Horizontal lines stop above the
# counter zone where the oven and props take over.
for y in (150, 300, 450, 600):
    rect(0, y, W - 1, y + 4, TILE)
for x in (128, 384, 640, 896):
    rect(x, 0, x + 4, 600, TILE)
rect(0, 776, W - 1, H - 1, FLOOR)
# Floorboard seams and staggered joints, simple and even.
for y in (836, 900, 964):
    rect(0, y, W - 1, y + 5, FLOOR_DARK)
for x in (180, 520, 830):
    rect(x, 782, x + 5, 836, FLOOR_DARK)
    rect(x + 120, 906, x + 125, 964, FLOOR_DARK)
# Skirting board where wall meets floor.
rect(0, 756, W - 1, 778, CREAM)
line(0, 756, W - 1, 756, INK, 5)
# Soft oval rug under the cookbook stack, teal to cool the
# warm floor and to stage the robot like a tiny podium.
ellipse(512, 946, 380, 66, TEAL, ow=7)
ellipse(512, 946, 312, 48, (66, 150, 148))

# ------------------------------------------------------------------
# Oven, lower left: the bread's birthplace, still glowing.
# Drawn before the robot so the hero overlaps its right edge
# and the depth order reads without any perspective tricks.
# ------------------------------------------------------------------
rrect(56, 560, 330, 856, 30, OVEN, ow=8)
rrect(56, 560, 330, 640, 30, (92, 116, 124), ow=6)
# Four control knobs along the oven's brow, one turned askew
# in spirit: the last knob's marker points a different way.
for i, kx in enumerate((104, 164, 224, 284)):
    circle(kx, 600, 17, STEEL, ow=5)
    line(kx, 600, kx + (10 if i == 3 else 0),
         600 - (6 if i == 3 else 13), INK, 5)
# Glowing window with a darker loaf silhouette inside, so the
# viewer understands a second loaf may already be in danger.
rrect(92, 668, 294, 812, 24, (66, 40, 30), ow=7)
rrect(108, 682, 278, 798, 18, OVEN_GLOW)
ellipse(193, 762, 66, 34, CRUST_DARK)
ellipse(178, 744, 44, 24, CRUST)
# Heat shimmer: three short wavy strokes above the oven top.
for hx in (120, 193, 266):
    arc(hx, 540, 20, 200, 340, (214, 164, 120), 6)
    arc(hx, 512, 15, 200, 340, (224, 180, 136), 5)

# ------------------------------------------------------------------
# Flour sack and mixing bowl, lower right: the ingredients
# that explain the white dust all over the hero.
# ------------------------------------------------------------------
# Sack body: a plump rounded shape with a folded top rim.
poly([(756, 700), (922, 700), (946, 892), (732, 892)],
     CREAM, ow=8)
rrect(748, 668, 930, 722, 20, (240, 226, 198), ow=7)
# Flour heaped above the rim, one proud white mound.
flour_puff(839, 664, 44)
text(839, 742, "FLOUR", 5, CORAL_DARK)
# A scoop resting against the sack, handle up, flour inside.
line(934, 820, 972, 736, STEEL, 13)
circle(940, 836, 30, TEAL, ow=6)
flour_puff(940, 824, 20)
# Mixing bowl in front of the sack, spoon leaning out of it,
# dough blob still clinging to the spoon like evidence.
ellipse(742, 902, 96, 52, TEAL, ow=8)
ellipse(742, 878, 96, 30, (84, 164, 162), ow=6)
ellipse(742, 874, 74, 20, CRUMB)
line(782, 866, 824, 806, (150, 104, 62), 14)
circle(830, 798, 19, CRUMB, ow=6)
flour_puff(700, 868, 18)


# ------------------------------------------------------------------
# Cookbook stack: the robot's podium and measuring stick.
# Three books, slightly offset, because a tiny baker climbs
# whatever the kitchen offers and calls it a stage.
# ------------------------------------------------------------------
rrect(356, 914, 676, 958, 10, CORAL_DARK, ow=7)
rect(372, 926, 660, 946, CREAM)
rrect(372, 876, 660, 918, 10, PLUM, ow=7)
rect(388, 888, 644, 906, CREAM)
rrect(388, 840, 644, 880, 10, TEAL, ow=7)
rect(404, 852, 628, 868, CREAM)
# Spine stripes so the stack reads as books, not cake layers.
for bx in (404, 436):
    rect(bx, 844, bx + 10, 876, GOLD)
for bx in (596, 620):
    rect(bx, 880, bx + 10, 914, GOLD)
flour_puff(420, 838, 20)
flour_puff(622, 840, 17)

# ------------------------------------------------------------------
# The robot. Arms first, so the body overlaps their roots;
# hands come later, after the loaf, gripping its underside.
# ------------------------------------------------------------------
# Arms stretched straight up under the loaf's weight. An ink
# underlay wider than the steel gives each arm its outline.
line(398, 668, 332, 384, INK, 46)
line(626, 668, 692, 378, INK, 46)
line(398, 668, 332, 384, STEEL, 32)
line(626, 668, 692, 378, STEEL, 32)
# Elbow joints: mint discs with a bolt dot, halfway up and
# clear of the cheeks so the arms read outside the head.
for ex, ey in ((362, 526), (662, 520)):
    circle(ex, ey, 27, MINT_DARK, ow=6)
    circle(ex, ey, 8, INK)
# Short legs and big oval feet planted on the top cookbook.
# Feet are oversized on purpose: earnest robots need footing
# when the loaf above them has its own weather system.
rrect(446, 786, 492, 846, 16, MINT_DARK, ow=6)
rrect(532, 786, 578, 846, 16, MINT_DARK, ow=6)
ellipse(462, 850, 52, 24, CORAL, ow=7)
ellipse(562, 850, 52, 24, CORAL, ow=7)
line(438, 838, 438, 858, INK, 5)
line(462, 836, 462, 860, INK, 5)
line(538, 836, 538, 860, INK, 5)
line(562, 838, 562, 860, INK, 5)

# Body: a plump mint capsule, chest pushed proudly forward.
ellipse(512, 718, 142, 128, MINT, ow=9)
ellipse(512, 700, 104, 96, MINT_LIGHT)
# Shoulder caps where the arms leave the body.
circle(398, 662, 36, MINT, ow=7)
circle(626, 662, 36, MINT, ow=7)
circle(398, 662, 10, MINT_DARK)
circle(626, 662, 10, MINT_DARK)
# Apron: coral panel over the belly, straps up to the neck.
poly([(442, 640), (582, 640), (606, 812), (418, 812)],
     CORAL, ow=8)
line(452, 642, 478, 596, CORAL_DARK, 16)
line(572, 642, 546, 596, CORAL_DARK, 16)
# Apron pocket with a spoon peeking out, ready for tasting.
rrect(466, 742, 558, 806, 16, CORAL_DARK, ow=6)
line(530, 748, 556, 700, STEEL, 11)
ellipse(560, 692, 15, 20, STEEL, ow=5)
# A flour handprint on the apron: palm plus four finger dots.
# It is the signature of a baker who wipes hands on the apron.
circle(472, 700, 17, FLOUR)
for fx, fy in ((452, 678), (466, 670), (482, 670), (496, 678)):
    circle(fx, fy, 7, FLOUR)
flour_puff(586, 716, 16)
flour_puff(448, 786, 15)

# Neck ring, then the head: big, round, and mostly face.
rrect(478, 588, 546, 626, 14, MINT_DARK, ow=6)
# Ear discs with coral centres, like little oven dials.
circle(356, 516, 34, MINT_DARK, ow=7)
circle(668, 516, 34, MINT_DARK, ow=7)
circle(356, 516, 14, CORAL)
circle(668, 516, 14, CORAL)
# No antenna: on top of the head it would hide under the
# loaf, and poking from the ear it read as a lollipop in
# the second render. The ear dials, elbow bolts, shoulder
# caps and steel arms already say robot four times over,
# and a fifth signal would only clutter the silhouette.
ellipse(512, 516, 156, 134, MINT, ow=9)
# Face screen: pale panel carrying eyes, smile and blush.
ellipse(512, 526, 126, 106, MINT_LIGHT)
# Eyes rolled up toward the loaf: white ovals, pupils high,
# highlights higher. The gaze must land on the bread, because
# the robot cannot believe it either and is checking again.
ellipse(458, 506, 34, 42, FLOUR, ow=6)
ellipse(566, 506, 34, 42, FLOUR, ow=6)
circle(458, 486, 17, EYE)
circle(566, 486, 17, EYE)
circle(452, 478, 6, FLOUR)
circle(560, 478, 6, FLOUR)
# Raised brows: two short arcs of pure "look what I did".
arc(458, 452, 34, 205, 335, INK, 9)
arc(566, 452, 34, 205, 335, INK, 9)
# Open smile, mid-cheer rather than posed: a wide thick arc
# for the grin and a small coral tongue tucked inside its
# lower curve. A tongue hanging below the arc read as a
# pacifier in the second render, so it stays inside now.
arc(512, 544, 50, 25, 155, INK, 12)
ellipse(512, 584, 21, 12, CORAL, ow=5)
ellipse(512, 578, 21, 9, CORAL)
# Blush on both cheeks, plus a flour smudge on the left one.
ellipse(412, 562, 27, 16, BLUSH)
ellipse(612, 562, 27, 16, BLUSH)
flour_puff(404, 540, 15)
flour_puff(626, 596, 13)
# No chin rivet either: a gold dot under the mouth read as
# a bell on a collar, and this robot is a baker, not a cat.

# Chef hat, squashed sideways on the left of the head.
# Ink lobes first, cream lobes inside them, then a tilted
# band polygon across the bottom: a hat that survived battle.
for hx, hy, hr in ((382, 402, 52), (440, 378, 60), (496, 398, 50)):
    circle(hx, hy, hr, INK)
for hx, hy, hr in ((382, 402, 43), (440, 378, 51), (496, 398, 41)):
    circle(hx, hy, hr, CREAM)
poly([(348, 440), (528, 408), (536, 452), (356, 484)],
     CREAM, ow=7)
line(356, 462, 532, 430, FLOUR_SHADE, 7)
flour_puff(440, 368, 24)
flour_puff(372, 414, 16)


# ------------------------------------------------------------------
# The loaf: hero, trophy and hazard in one. Its outline is a
# hand-plotted polygon because lopsided is a shape, not a
# decoration: a towering left dome, a long sagging slope, and
# a thin right tail drooping well below the grip line.
# ------------------------------------------------------------------
loaf = [(212, 314), (192, 238), (232, 164), (326, 108),
        (452, 88), (574, 104), (664, 148), (736, 214),
        (806, 298), (852, 378), (804, 400), (738, 366),
        (644, 378), (522, 390), (404, 382), (290, 360)]
poly(loaf, CRUST, ow=10)
# Pale top light following the dome, inset from the outline
# so the crust edge stays dark and readable at small size.
poly([(238, 222), (272, 162), (352, 122), (462, 108),
      (566, 122), (646, 162), (700, 214), (612, 196),
      (500, 178), (386, 186), (292, 214)], CRUST_LIGHT)
# Dark underside band along the sagging bottom edge, deepest
# under the drooping tail where the crumb is most compressed.
poly([(290, 360), (404, 382), (522, 390), (644, 378),
      (738, 366), (804, 400), (852, 378), (792, 332),
      (702, 322), (562, 344), (422, 346), (318, 332)],
     CRUST_DARK)
# Scoring slashes across the dome: dark groove first, pale
# crumb line inside it, angled like a baker's confident cuts.
# They shrink toward the tail, following the loaf's collapse.
for (x0, y0, x1, y1, w) in ((330, 202, 404, 164, 34),
                            (462, 182, 538, 150, 34),
                            (590, 202, 656, 176, 28),
                            (696, 250, 746, 234, 20)):
    line(x0, y0, x1, y1, CRUST_DARK, w)
    line(x0, y0 - 4, x1, y1 - 4, CRUMB, w - 14)
# A flour dusting still sitting on the crust from the banneton:
# small cream patches, not white ovals, so no fried eggs appear.
ellipse(392, 136, 36, 11, CRUMB)
ellipse(544, 126, 28, 9, CRUMB)
ellipse(292, 200, 22, 8, CRUMB)
ellipse(632, 258, 20, 9, CRUST_LIGHT)
ellipse(362, 266, 16, 8, CRUST_LIGHT)
# Cracks near the tail tip: the droop is under real strain.
line(788, 330, 820, 362, CRUST_DARK, 7)
line(764, 316, 792, 344, CRUST_DARK, 6)

# Hands gripping the underside, drawn over the loaf so the
# hold is unmistakable: mint palms, three finger bumps each,
# thumbs hooked around the front edge of the crust.
for hx, hy in ((332, 384), (692, 378)):
    ellipse(hx, hy, 40, 30, MINT, ow=7)
    for dx in (-26, 0, 26):
        circle(hx + dx, hy - 24, 15, MINT, ow=6)
        circle(hx + dx, hy - 24, 15, MINT)
    ellipse(hx, hy + 6, 30, 18, MINT_LIGHT)
flour_puff(332, 362, 15)
flour_puff(692, 356, 15)

# Wobble arcs at both ends of the loaf: the left dome teeters
# one way, the drooping tail swings the other, and the robot
# holds on with the confidence of a first-time champion.
arc(196, 196, 58, 150, 285, CORAL_DARK, 9)
arc(196, 196, 84, 165, 270, GOLD, 8)
arc(856, 300, 52, -55, 75, CORAL_DARK, 9)
arc(856, 300, 78, -40, 60, GOLD, 8)
# Pride sparkles and falling flour around the trophy loaf.
sparkle(150, 120, 30)
sparkle(886, 150, 26)
sparkle(812, 84, 20)
sparkle(262, 64, 20)
sparkle(920, 430, 20)
sparkle(104, 452, 20)
for fx, fy, fr in ((238, 386, 12), (776, 438, 11), (716, 452, 8),
                   (306, 424, 8), (512, 66, 7), (160, 330, 8),
                   (884, 520, 8), (128, 620, 7)):
    flour_puff(fx, fy, fr)
# Flour drifts on the floor where the battle was fought.
flour_puff(300, 930, 30)
flour_puff(724, 940, 26)
flour_puff(512, 986, 22)

# ------------------------------------------------------------------
# The sign: FIRST LOAF! leaning against the cookbook stack.
# Small type, second beat, rewards the viewer who looks twice
# after the loaf has already landed the main joke.
# ------------------------------------------------------------------
rrect(338, 920, 690, 982, 16, CREAM, ow=7)
circle(366, 951, 9, TEAL, ow=4)
circle(662, 951, 9, TEAL, ow=4)
text(514, 938, "FIRST LOAF!", 4, RED)

# ------------------------------------------------------------------
# PNG encoding by hand: signature, IHDR, one IDAT, IEND.
# Each scanline carries filter byte 0 (no filtering); zlib
# does the compression, and flat cartoon colour lands far
# under the one-mebibyte gate limit.
# ------------------------------------------------------------------
def chunk(tag, data):
    # Length, type, payload, then CRC over type plus payload.
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


raw = bytearray()
for y in range(H):
    raw.append(0)                                # filter: none
    raw += px[y * W * 3:(y + 1) * W * 3]
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))

# The gate reads exactly /output/entry.png. Locally that folder
# may not be writable, so fall back to ./entry.png for testing;
# in the scoring room the first branch is the one that runs.
try:
    os.makedirs("/output", exist_ok=True)
    out = "/output/entry.png"
    with open(out, "wb") as f:
        f.write(png)
except OSError:
    out = "entry.png"
    with open(out, "wb") as f:
        f.write(png)
print(out, len(png), "bytes", W, "x", H)
