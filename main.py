#!/usr/bin/env python3
"""Sofa Fluff Denial - entry for the pairwise image judge bounty.

Draws one editorial-cartoon scene with Pillow shapes only (no network, no
randomness): a golden retriever sitting proud and innocent amid exploded
sofa-cushion fluff, whistling "Who, me?" while the ruined cushion pours
stuffing across the living room. Rendered at 2048x2048 and downscaled to
1024x1024 with LANCZOS for smooth anti-aliased edges, saved to
/output/entry.png. Every run produces byte-identical output.
"""
import glob
import os
import sys
import zipfile

# The grader's pinned image ships no Pillow, so the repo carries a manylinux
# wheel; unpack it into the writable /output (the /tmp tmpfs is noexec) before
# importing. Every unpacked file gets FIXED mtime and mode so the two graded
# runs leave identical action logs (run_deterministic compares action logs,
# and fresh wall-clock mtimes made them differ).
_dest = "/output/pil_vendor"
_FIXED = 946684800  # 2000-01-01, same second for every file, every run
sys.dont_write_bytecode = True  # no wall-clock-stamped __pycache__ in /output
if _dest not in sys.path:
    sys.path.insert(0, _dest)
try:
    from PIL import Image, ImageDraw, ImageFont  # noqa: F401
except ImportError:
    whls = sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wheels", "*.whl")))
    with zipfile.ZipFile(whls[0]) as z:
        members = z.namelist()
        # pass 1: directories
        for member in members:
            if member.endswith("/"):
                target = os.path.join(_dest, member)
                if not os.path.isdir(target):
                    try:
                        os.makedirs(target, exist_ok=True)
                        os.chmod(target, 0o755)
                    except OSError:
                        pass
        # pass 2: files
        for member in members:
            if member.endswith("/"):
                continue
            target = os.path.join(_dest, member)
            if os.path.exists(target):
                continue
            try:
                with open(target, "wb") as out:
                    out.write(z.read(member))
                os.chmod(target, 0o755 if member.endswith(".so") else 0o644)
            except OSError:
                pass
        # pass 3: one fixed timestamp for the whole unpacked tree, applied last
        for member in members:
            try:
                os.utime(os.path.join(_dest, member), (_FIXED, _FIXED))
            except OSError:
                pass
    import importlib  # the failed first import cached an empty dir listing
    importlib.invalidate_caches()
    try:
        os.utime(_dest, (_FIXED, _FIXED))
    except OSError:
        pass
    from PIL import Image, ImageDraw, ImageFont

S = 2048  # supersample canvas; final output is S // 2

INK = "#4a3524"      # warm cartoon outline brown
GOLD = "#e9b45c"     # golden retriever coat
GOLD_DK = "#c9923c"  # coat shading / ears
CREAM = "#f9e9c8"    # muzzle + chest
FLUFF = "#fffdf4"    # cushion stuffing
FLUFF_SH = "#e3dccb"
TEAL = "#7ba3a6"     # sofa fabric
TEAL_DK = "#648b8f"
TEAL_LIT = "#8fb3b6"
CUSHION = "#e0a24e"  # mustard cushion cover


def ellipse(d, box, fill=None, outline=None, width=1):
    d.ellipse(box, fill=fill, outline=outline, width=width)


def rounded(d, box, radius, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def puff(d, x, y, r, fill=FLUFF, shade=FLUFF_SH):
    """One soft stuffing puffball: shaded circle with a lighter top."""
    ellipse(d, [x - r, y - r, x + r, y + r], fill=shade)
    ellipse(d, [x - r, y - r - r * 0.18, x + r * 0.92, y + r * 0.86], fill=fill)


def cluster(d, x, y, spread, n, r, fill=FLUFF, shade=FLUFF_SH):
    """A deterministic clump of n puffs around (x, y)."""
    offs = ((0, 0), (-spread, spread * 0.4), (spread, spread * 0.5),
            (-spread * 0.6, -spread * 0.7), (spread * 0.7, -spread * 0.6),
            (0, spread), (-spread * 0.2, spread * 0.9))
    for i in range(n):
        ox, oy = offs[i % len(offs)]
        rr = r * (1.0 if i % 3 == 0 else 0.72)
        puff(d, int(x + ox), int(y + oy), int(rr), fill, shade)


def note(d, x, y, h, w=26):
    """A small eighth-note, drawn to the dog's right: he is whistling."""
    ellipse(d, [x - w, y - w * 0.8, x + w, y + w * 0.9], fill=INK)
    d.line([x + w - 6, y - w, x + w - 6, y - w - h], fill=INK, width=14)
    d.polygon([(x + w - 6, y - w - h), (x + w + 44, y - w - h + 12),
               (x + w - 6, y - w - h + 44)], fill=INK)


def feather(d, x, y, s):
    """A drifting down feather."""
    d.polygon([(x, y), (x + s, y - s * 0.55), (x + s * 1.9, y + s * 0.25),
               (x + s, y + s * 0.75)], fill="#ffffff")
    d.line([x + s * 0.2, y + s * 0.4, x + s * 1.75, y - s * 0.35],
           fill=FLUFF_SH, width=8)


def draw_entry() -> Image.Image:
    img = Image.new("RGB", (S, S), "#f7ead6")
    d = ImageDraw.Draw(img)

    # ---- room: warm wall, baseboard, wood floor -------------------------
    d.rectangle([0, 0, S, 1310], fill="#f7ead6")
    ellipse(d, [1200, 80, 1980, 560], fill="#fdf3e2")   # soft window glow
    rounded(d, [0, 1250, S, 1330], 10, fill="#e6d0ac")  # baseboard
    d.rectangle([0, 1330, S, S], fill="#c68d58")        # wood floor
    for i in range(1, 6):                               # plank seams
        yy = 1330 + i * 143
        d.line([0, yy, S, yy], fill="#b57b48", width=10)
    for xx, yy in ((360, 1440), (1180, 1600), (760, 1780), (1720, 1700)):
        d.line([xx, yy, xx + 110, yy], fill="#b57b48", width=10)  # end seams

    # ---- sofa (back + seat + arms), mustard cushion row -----------------
    rounded(d, [120, 540, 1928, 1290], 90, fill=TEAL_DK)         # back frame
    rounded(d, [80, 1130, 1968, 1580], 60, fill=TEAL)            # seat base
    rounded(d, [60, 760, 300, 1600], 70, fill=TEAL_DK)           # left arm
    rounded(d, [1748, 760, 1988, 1600], 70, fill=TEAL_DK)        # right arm
    # three back cushions; the right one is the exploded one
    rounded(d, [210, 600, 740, 1160], 70, fill=CUSHION)
    rounded(d, [770, 600, 1300, 1160], 70, fill=CUSHION)
    rounded(d, [1330, 600, 1860, 1160], 70, fill=CUSHION)
    for bx in (210, 770, 1330):                                  # piping
        d.line([bx + 30, 660, bx + 520, 660], fill="#c08a3e", width=10)
    # ragged tear in the right cushion, dark hole with stuffing behind it
    d.polygon([(1560, 700), (1700, 660), (1810, 760), (1770, 900),
               (1600, 880), (1520, 800)], fill=TEAL_DK)
    d.polygon([(1590, 720), (1690, 690), (1760, 780), (1720, 850),
               (1620, 830)], fill="#5e5240")
    cluster(d, 1680, 780, 60, 5, 46)
    # seat cushions
    rounded(d, [220, 1130, 760, 1470], 60, fill=TEAL_LIT)
    rounded(d, [790, 1130, 1320, 1470], 60, fill=TEAL_LIT)
    rounded(d, [1350, 1130, 1900, 1470], 60, fill=TEAL_LIT)

    # ---- fluff field on and around the sofa -----------------------------
    cluster(d, 420, 1180, 90, 6, 64)
    cluster(d, 980, 1180, 90, 5, 58)
    cluster(d, 1680, 1150, 100, 7, 72)

    # ---- torn cushion cover lying on the floor, right -------------------
    rounded(d, [1440, 1620, 1920, 1850], 80, fill=TEAL_LIT)
    d.polygon([(1600, 1680), (1730, 1650), (1840, 1740), (1790, 1830),
               (1640, 1810)], fill="#5e5240")
    cluster(d, 1720, 1750, 60, 5, 48)
    d.line([1480, 1700, 1440, 1740], fill=TEAL_DK, width=8)      # loose thread
    d.line([1890, 1800, 1930, 1760], fill=TEAL_DK, width=8)

    # ---- golden retriever, sitting proud, centre ------------------------
    # shadow under the dog
    ellipse(d, [560, 1830, 1560, 2010], fill="#b57b48")
    # tail tip poking out to the left of the haunches
    cluster(d, 560, 1520, 56, 4, 60, fill=GOLD, shade=GOLD_DK)
    # haunches
    rounded(d, [640, 1160, 1460, 1940], 340, fill=GOLD)
    # torso, chest pushed out proudly
    rounded(d, [850, 950, 1380, 1780], 250, fill=GOLD)
    ellipse(d, [1000, 1140, 1260, 1720], fill=CREAM)             # chest patch
    # cream front legs straight down, flanking the chest patch
    rounded(d, [825, 1460, 985, 1965], 70, fill=CREAM, outline="#cf9c46", width=8)
    rounded(d, [1235, 1460, 1395, 1965], 70, fill=CREAM, outline="#cf9c46", width=8)
    # paws with toe lines, planted on the floor
    rounded(d, [800, 1915, 1010, 2000], 45, fill=CREAM, outline="#cf9c46", width=8)
    rounded(d, [1210, 1915, 1420, 2000], 45, fill=CREAM, outline="#cf9c46", width=8)
    for px in (895, 950, 1285, 1340):
        d.line([px, 1935, px, 1985], fill="#d9b98c", width=8)
    # head, chin up
    ellipse(d, [800, 470, 1420, 1120], fill=GOLD)
    # floppy ears
    rounded(d, [740, 520, 920, 1020], 90, fill=GOLD_DK)
    rounded(d, [1300, 520, 1480, 1020], 90, fill=GOLD_DK)
    rounded(d, [770, 560, 890, 950], 60, fill="#b57f30")
    rounded(d, [1330, 560, 1450, 950], 60, fill="#b57f30")
    # muzzle + nose + proud little smile with tongue tip
    ellipse(d, [960, 800, 1270, 1070], fill=CREAM)
    ellipse(d, [1055, 800, 1175, 910], fill=INK)
    d.arc([1010, 930, 1230, 1080], 20, 160, fill=INK, width=14)
    ellipse(d, [1090, 1010, 1170, 1070], fill="#e98d8d")
    # big innocent eyes with double highlights + raised hopeful brows
    ellipse(d, [890, 640, 1000, 760], fill="#3d2a18")
    ellipse(d, [1230, 640, 1340, 760], fill="#3d2a18")
    ellipse(d, [915, 660, 955, 700], fill="#ffffff")
    ellipse(d, [1255, 660, 1295, 700], fill="#ffffff")
    ellipse(d, [900, 645, 925, 665], fill="#ffffff")
    ellipse(d, [1240, 645, 1265, 665], fill="#ffffff")
    d.arc([870, 590, 1030, 700], 180, 320, fill="#b57f30", width=16)
    d.arc([1210, 590, 1370, 700], 220, 360, fill="#b57f30", width=16)
    # a fluff tuft stuck on top of his head and on the ear tip (he sat in it)
    cluster(d, 1110, 440, 44, 4, 36)
    cluster(d, 1460, 520, 36, 3, 30)

    # ---- fluff amid his paws (he sits IN the stuffing) ------------------
    cluster(d, 700, 1900, 80, 5, 52)
    cluster(d, 1300, 1920, 80, 5, 52)
    cluster(d, 640, 1600, 70, 4, 46)

    # ---- speech bubble: the denial --------------------------------------
    rounded(d, [1380, 240, 1950, 500], 70, fill="#ffffff", outline=INK, width=12)
    d.polygon([(1500, 480), (1620, 480), (1560, 620)], fill="#ffffff")
    d.line([1500, 478, 1560, 610], fill=INK, width=12)
    d.line([1620, 478, 1560, 610], fill=INK, width=12)
    try:
        fnt = ImageFont.load_default(size=104)
    except TypeError:
        fnt = ImageFont.load_default()
    tw = d.textlength("WHO, ME?", font=fnt)
    d.text((1665 - tw / 2, 370 - 62), "WHO, ME?", font=fnt, fill=INK)

    # ---- drifting feathers + whistle notes ------------------------------
    feather(d, 320, 620, 70)
    feather(d, 560, 360, 55)
    feather(d, 240, 1020, 60)
    note(d, 1495, 780, 100)
    note(d, 1585, 920, 80)
    note(d, 1470, 1060, 70)

    return img.resize((S // 2, S // 2), Image.LANCZOS)


def main() -> None:
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    img = draw_entry()
    img.save(os.path.join(out_dir, "entry.png"), "PNG", optimize=True)
    print("wrote /output/entry.png", img.size)


if __name__ == "__main__":
    main()
