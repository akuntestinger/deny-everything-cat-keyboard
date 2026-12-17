#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.
Pure-stdlib procedural illustration -> /output/entry.png (1024x1024).
Drawn at 2x and box-downscaled for anti-aliasing. No dependencies.
"""
import os, struct, zlib, math

SS = 2
W = H = 1024
CW, CH = W * SS, H * SS
buf = bytearray(CW * CH * 3)

def C(hexs):
    return (int(hexs[1:3], 16), int(hexs[3:5], 16), int(hexs[5:7], 16))

def span(y, x0, x1, col):
    if y < 0 or y >= CH: return
    x0 = max(0, x0); x1 = min(CW, x1)
    if x1 <= x0: return
    i = (y * CW + x0) * 3
    buf[i:i+(x1-x0)*3] = bytes(col) * (x1-x0)

def blend(x, y, col, a=1.0):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        buf[i], buf[i+1], buf[i+2] = col

def s(v):
    return v * SS

def rect(x0, y0, x1, y1, col, a=1.0):
    for y in range(int(s(y0)), int(s(y1))):
        span(y, int(s(x0)), int(s(x1)), col)

def rrect(x0, y0, x1, y1, r, col, a=1.0):
    for y in range(int(s(y0)), int(s(y1))):
        yy = y / SS
        dy = max(y0 + r - yy, 0, yy - (y1 - r))
        inset = 0 if dy == 0 else r - math.sqrt(max(0, r*r - dy*dy))
        span(y, int(s(x0+inset)), int(s(x1-inset)), col)

def ellipse(cx, cy, rx, ry, col, a=1.0, rot=0.0):
    if rot:
        pts = [(cx + rx*math.cos(t)*math.cos(rot) - ry*math.sin(t)*math.sin(rot),
                cy + rx*math.cos(t)*math.sin(rot) + ry*math.sin(t)*math.cos(rot))
               for t in [i*math.pi/40 for i in range(80)]]
        poly(pts, col); return
    for y in range(int(s(cy-ry)), int(s(cy+ry))):
        v = (y/SS - cy) / ry
        if abs(v) >= 1: continue
        dx = rx * math.sqrt(1 - v*v)
        span(y, int(s(cx-dx)), int(s(cx+dx)), col)

def poly(pts, col, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(int(s(min(ys))), int(s(max(ys)))):
        yy = y / SS
        nodes = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]; x2, y2 = pts[(i+1) % n]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            span(y, int(s(nodes[i])), int(s(nodes[i+1])), col)

def line(x1, y1, x2, y2, w, col, a=1.0):
    d = math.hypot(x2-x1, y2-y1) or 1
    nx, ny = -(y2-y1)/d*w/2, (x2-x1)/d*w/2
    poly([(x1+nx,y1+ny),(x2+nx,y2+ny),(x2-nx,y2-ny),(x1-nx,y1-ny)], col)
    ellipse(x1, y1, w/2, w/2, col)
    ellipse(x2, y2, w/2, w/2, col)

def arc(cx, cy, rx, ry, a0, a1, w, col, a=1.0):
    steps = 48; prev = None
    for i in range(steps+1):
        t = a0 + (a1-a0) * i / steps
        p = (cx + rx*math.cos(t), cy + ry*math.sin(t))
        if prev: line(prev[0], prev[1], p[0], p[1], w, col)
        prev = p

# ---- tiny 5x7 bitmap font for the gibberish + keycap letter ----
FONT = {
 'a':["01110","10001","10001","11111","10001","10001","10001"],
 'b':["11110","10001","10001","11110","10001","10001","11110"],
 'c':["01110","10001","10000","10000","10000","10001","01110"],
 'd':["11100","10010","10001","10001","10001","10010","11100"],
 'e':["11111","10000","10000","11110","10000","10000","11111"],
 'f':["11111","10000","10000","11110","10000","10000","10000"],
 'g':["01110","10001","10000","10111","10001","10001","01111"],
 'h':["10001","10001","10001","11111","10001","10001","10001"],
 'i':["01110","00100","00100","00100","00100","00100","01110"],
 'j':["00111","00010","00010","00010","00010","10010","01100"],
 'k':["10001","10010","10100","11000","10100","10010","10001"],
 'l':["10000","10000","10000","10000","10000","10000","11111"],
 'm':["10001","11011","10101","10101","10001","10001","10001"],
 'n':["10001","11001","10101","10011","10001","10001","10001"],
 'o':["01110","10001","10001","10001","10001","10001","01110"],
 'p':["11110","10001","10001","11110","10000","10000","10000"],
 'q':["01110","10001","10001","10001","10101","10010","01101"],
 'r':["11110","10001","10001","11110","10100","10010","10001"],
 's':["01111","10000","10000","01110","00001","00001","11110"],
 't':["11111","00100","00100","00100","00100","00100","00100"],
 'u':["10001","10001","10001","10001","10001","10001","01110"],
 'v':["10001","10001","10001","10001","10001","01010","00100"],
 'w':["10001","10001","10001","10101","10101","11011","10001"],
 'x':["10001","01010","00100","00100","00100","01010","10001"],
 'y':["10001","10001","01010","00100","00100","00100","00100"],
 'z':["11111","00001","00010","00100","01000","10000","11111"],
 ';':["00100","00100","00000","00000","00100","00100","01000"],
 ',':["00000","00000","00000","00000","00100","00100","01000"],
 '[':["00111","00100","00100","00100","00100","00100","00111"],
 ']':["11100","00100","00100","00100","00100","00100","11100"],
 'A':["01110","10001","10001","11111","10001","10001","10001"],
 ' ':["00000"]*7,
}
def text(x, y, txt, scale, col, a=1.0, rot=0.0):
    ca, sa = math.cos(rot), math.sin(rot)
    cx = 0
    for ch in txt:
        glyph = FONT.get(ch, FONT[' '])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    lx, ly = cx + gx*scale, gy*scale
                    px = x + lx*ca - ly*sa
                    py = y + lx*sa + ly*ca
                    # stamp a rotated block
                    for dy in range(int(scale*SS)):
                        for dx in range(int(scale*SS)):
                            ox = (dx/SS - scale/2); oy = (dy/SS - scale/2)
                            blend(int(s(px + ox*ca - oy*sa)), int(s(py + ox*sa + oy*ca)), col, a)
        cx += 6 * scale

# ================= palette =================
INK    = C("#1c1430")
BG_TOP = C("#171233"); BG_BOT = C("#0b0820")
GLOW   = C("#35c8e8")
SCREEN = C("#bdf3ff"); SCREEN2 = C("#7fe0f7")
BEZEL  = C("#241a45")
ORANGE = C("#f59a3c"); ORANGE_D = C("#d9761f"); CREAM = C("#fff1dc")
PINK   = C("#ff8fab"); NOSE = C("#e85d75")
KEY    = C("#3a2f63"); KEY_TOP = C("#5a4b96"); KEY_LIT = C("#ffd23f")
DESK   = C("#241a45")

# ---- background gradient + screen glow ----
for y in range(H):
    t = y / H
    col = tuple(int(BG_TOP[i]*(1-t) + BG_BOT[i]*t) for i in range(3))
    rect(0, y, W, y+1, col)
for r, col in [(620, C("#1d2a5e")), (520, C("#1e3a6e")), (430, C("#1f4a7a"))]:
    ellipse(512, 320, r, r*0.72, col)

# ---- monitor ----
rrect(118, 58, 906, 572, 26, BEZEL)
rrect(146, 86, 878, 544, 14, SCREEN)
# screen gradient bands
for i in range(28):
    yy = 86 + i * 16.4
    rect(146, yy, 878, yy+16.4, tuple(int(SCREEN[j]*(1-i*0.014)+SCREEN2[j]*i*0.014) for j in range(3)))
# window dots
for i, col in enumerate([C("#ff5d5d"), C("#ffd23f"), C("#5dd95d")]):
    ellipse(178 + i*34, 116, 11, 11, col)
rect(146, 136, 878, 142, C("#8fd8ee"))
# gibberish (big, dark on glowing screen) - visible around the cat
GT = C("#123a5e")
text(172, 162, "asdfghjkl;;;", 7.2, GT)
text(172, 232, "qwertyuiop[[", 7.2, GT)
text(636, 302, "bnm,,,", 7.2, GT)
text(172, 302, "lkjhgfdsa", 7.2, GT)
text(600, 162, ";;;;", 7.2, GT)
# blinking cursor block
rect(806, 452, 846, 512, GT)
# monitor stand
poly([(452, 572), (572, 572), (606, 640), (418, 640)], BEZEL)

# ---- tail (behind body, right side, tip up with motion lines) ----
pts = [(690, 800), (836, 796), (922, 724), (930, 624)]
for i in range(len(pts)-1):
    line(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], 54, ORANGE)
ellipse(930, 624, 28, 28, CREAM)
for dx in (-40, 0, 40):
    line(930+dx, 552, 930+dx*1.3, 516, 9, C("#ffe9a8"))

# ---- body ----
ellipse(512, 700, 238, 205, ORANGE)
ellipse(512, 748, 140, 140, CREAM)
# body stripes
for (x, y, r) in [(330, 640, .5), (322, 706, .35), (694, 640, -.5), (702, 706, -.35)]:
    arc(x, y, 46, 30, 0.4, 2.2, 15, ORANGE_D)

# ---- raised left paw ("not me") ----
line(356, 676, 252, 580, 86, ORANGE)          # arm
ellipse(238, 548, 76, 84, ORANGE)              # paw
ellipse(238, 566, 40, 34, PINK)                # main pad
for (x, y) in [(186, 500), (224, 482), (264, 482), (298, 502)]:
    ellipse(x, y, 17, 21, PINK)                # toe beans

# ---- keyboard (foreground, perspective rows) ----
poly([(28, 996), (70, 712), (954, 712), (996, 996)], DESK)
rows = [(726, 34, 15), (772, 40, 14), (826, 48, 13), (890, 58, 12)]
pressed = (2, 9)  # row, col -> glowing key under right paw
for ri, (yy, kh, n) in enumerate(rows):
    kw = 900 / n
    x0 = 62 + ri * -8
    for ci in range(n):
        x = x0 + ci * kw
        if ri == 3 and 4 <= ci <= 7:   # spacebar
            if ci == 4:
                rrect(x+4, yy, x+kw*4-4, yy+kh, 9, KEY_TOP)
            continue
        col = KEY_LIT if (ri, ci) == pressed else KEY_TOP
        rrect(x+4, yy, x+kw-4, yy+kh, 9, col)
        rrect(x+9, yy+4, x+kw-9, yy+kh-10, 7, C("#6f5fb3") if (ri, ci) != pressed else C("#ffe27a"))
# glow on pressed key
ellipse(716, 852, 88, 44, KEY_LIT)

# hind paws + haunches sitting ON the keyboard, tail draped over its edge
ellipse(300, 742, 92, 46, ORANGE)
ellipse(724, 742, 92, 46, ORANGE)
for hx in (252, 300, 348):
    line(hx, 716, hx, 742, 6, ORANGE_D)
line(880, 700, 930, 624, 46, ORANGE)
ellipse(930, 624, 28, 28, CREAM)

# ---- right paw planted on the glowing key ----
line(648, 700, 706, 812, 88, ORANGE)
ellipse(714, 838, 72, 52, ORANGE)
for (x, y) in [(664, 872), (700, 882), (738, 882), (770, 868)]:
    ellipse(x, y, 19, 16, ORANGE)
    line(x-12, y+6, x+12, y+6, 5, ORANGE_D)

# ---- head (tilted: features shifted, one ear flopped) ----
HX, HY = 500, 428
# ears
poly([(348, 330), (322, 168), (470, 252)], ORANGE)          # left ear up
poly([(340, 306), (332, 208), (424, 262)], PINK)
poly([(652, 330), (716, 196), (556, 250)], ORANGE)          # right ear
poly([(648, 304), (688, 228), (588, 262)], PINK)
ellipse(HX, HY, 216, 196, ORANGE)
# forehead stripes
for dx in (-72, 0, 72):
    line(HX+dx, HY-178, HX+dx*0.9, HY-118, 17, ORANGE_D)
# muzzle / cheeks
ellipse(HX-58, HY+96, 86, 62, CREAM)
ellipse(HX+66, HY+92, 86, 62, CREAM)
# blush
ellipse(HX-148, HY+70, 34, 20, C("#ffb3c2"))
ellipse(HX+156, HY+62, 34, 20, C("#ffb3c2"))
# eyes: huge, innocent, looking at camera
for ex, ey in [(HX-92, HY-6), (HX+96, HY-16)]:
    ellipse(ex, ey, 52, 60, C("#ffffff"))
    ellipse(ex, ey+4, 40, 48, C("#2e7d4f"))
    ellipse(ex, ey+6, 27, 36, INK)
    ellipse(ex-13, ey-16, 13, 13, C("#ffffff"))
    ellipse(ex+14, ey+20, 7, 7, C("#ffffff"))
# raised pleading brows
arc(HX-92, HY-96, 56, 34, math.pi*1.08, math.pi*1.92, 13, ORANGE_D)
arc(HX+96, HY-106, 56, 34, math.pi*1.08, math.pi*1.92, 13, ORANGE_D)
# nose + tiny w mouth (nervous denial)
poly([(HX-20, HY+62), (HX+24, HY+62), (HX+2, HY+88)], NOSE)
arc(HX-26, HY+86, 28, 22, 0.15*math.pi, 0.95*math.pi, 9, INK)
arc(HX+30, HY+86, 28, 22, 0.05*math.pi, 0.85*math.pi, 9, INK)
# whiskers
for sgn in (-1, 1):
    for dy, tilt in [(-8, -26), (16, 0), (40, 26)]:
        line(HX + sgn*120, HY+66+dy, HX + sgn*252, HY+66+dy+tilt, 6, C("#ffffff"))
# sweat drop of guilt
ellipse(HX-212, HY-70, 17, 24, C("#7fe0f7"))
poly([(HX-226, HY-78), (HX-198, HY-78), (HX-212, HY-120)], C("#7fe0f7"))

# ---- THE GAG: keycap stuck on the forehead ----
import math as _m
ang = -0.42; kx, ky, ks = HX+138, HY-150, 46
corners = []
for (dx, dy) in [(-ks,-ks),(ks,-ks),(ks,ks),(-ks,ks)]:
    corners.append((kx + dx*_m.cos(ang) - dy*_m.sin(ang),
                    ky + dx*_m.sin(ang) + dy*_m.cos(ang)))
poly(corners, KEY)
inner = []
for (dx, dy) in [(-ks+11,-ks+11),(ks-11,-ks+11),(ks-11,ks-11),(-ks+11,ks-11)]:
    inner.append((kx + dx*_m.cos(ang) - dy*_m.sin(ang),
                  ky + dx*_m.sin(ang) + dy*_m.cos(ang)))
poly(inner, KEY_TOP)
text(kx-21, ky-29, "A", 8.4, C("#ffffff"), rot=ang)

# ---- downscale 2x -> 1x and write PNG ----
out = bytearray(W * H * 3)
for y in range(H):
    for x in range(W):
        i = (y*W + x) * 3
        for ch in range(3):
            tot = 0
            for dy in range(SS):
                base = ((y*SS+dy)*CW + x*SS) * 3 + ch
                for dx in range(SS):
                    tot += buf[base + dx*3]
            out[i+ch] = tot // (SS*SS)

def chunk(tag, data):
    c = struct.pack(">I", len(data)) + tag + data
    return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

raw = b"".join(b"\x00" + bytes(out[y*W*3:(y+1)*W*3]) for y in range(H))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as f:
    f.write(png)
os.chmod("/output/entry.png", 0o644)
print("wrote /output/entry.png", len(png), "bytes")
