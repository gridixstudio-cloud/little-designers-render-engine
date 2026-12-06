#!/usr/bin/env python3
"""Render a reusable, lightweight 2D Cartoon Piko animation with Pillow.

No AI credits, external assets, paid APIs, Blender, or network access required.
This is an original vector-like procedural 2D interpretation of Piko's written
character brief. It is a first visual prototype, not a traced copy of the
private master reference.
"""
import argparse
import math
from pathlib import Path
from PIL import Image, ImageDraw


def ellipse(draw, box, fill, outline=None, width=1):
    draw.ellipse(tuple(int(v) for v in box), fill=fill, outline=outline, width=width)


def line(draw, pts, fill, width=4):
    draw.line([(int(x), int(y)) for x, y in pts], fill=fill, width=width, joint="curve")


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(tuple(int(v) for v in box), radius=radius, fill=fill, outline=outline, width=width)


def draw_piko(frame, t, total):
    w, h = 720, 1280
    im = Image.new("RGB", (w, h), "#F6EBDD")
    d = ImageDraw.Draw(im)
    # Simple pastel studio background and ground.
    ellipse(d, (105, 145, 615, 655), "#F2DDC5")
    rounded(d, (0, 1035, w, h), 0, "#E9D9C5")
    ellipse(d, (190, 1050, 530, 1110), "#D8C6B2")

    # Gentle body bob; wave starts after the first second.
    bob = int(7 * math.sin(t * math.tau * 1.2))
    wave = max(0.0, min(1.0, (t - 0.9) / 0.7))
    wave *= max(0.0, min(1.0, (total - t) / 0.35))
    cx, yoff = 360, bob

    # Legs, shoes and shorts.
    rounded(d, (278, 860+yoff, 345, 1015+yoff), 28, "#F2BFA5")
    rounded(d, (375, 860+yoff, 442, 1015+yoff), 28, "#F2BFA5")
    ellipse(d, (250, 978+yoff, 360, 1050+yoff), "#242629")
    ellipse(d, (365, 978+yoff, 475, 1050+yoff), "#242629")
    rounded(d, (270, 790+yoff, 450, 905+yoff), 35, "#34383B")

    # Torso and aqua sleeves.
    rounded(d, (250, 570+yoff, 470, 850+yoff), 72, "#A9D5CE")
    ellipse(d, (218, 590+yoff, 315, 730+yoff), "#A9D5CE")
    ellipse(d, (405, 590+yoff, 502, 730+yoff), "#A9D5CE")

    # Left arm relaxed.
    line(d, [(260, 655+yoff), (225, 760+yoff), (235, 820+yoff)], "#F2BFA5", 34)
    ellipse(d, (211, 800+yoff, 258, 850+yoff), "#F2BFA5")



    # Apron skirt, bib, straps, pockets.
    rounded(d, (270, 610+yoff, 450, 875+yoff), 30, "#FFF5DF", "#D8C9AA", 4)
    rounded(d, (300, 555+yoff, 420, 690+yoff), 24, "#FFF5DF", "#D8C9AA", 4)
    rounded(d, (300, 520+yoff, 328, 635+yoff), 12, "#FFF5DF")
    rounded(d, (392, 520+yoff, 420, 635+yoff), 12, "#FFF5DF")
    ellipse(d, (310, 625+yoff, 326, 641+yoff), "#C9B995")
    ellipse(d, (394, 625+yoff, 410, 641+yoff), "#C9B995")
    rounded(d, (292, 755+yoff, 352, 815+yoff), 12, "#F7E9CC", "#D8C9AA", 3)
    rounded(d, (368, 755+yoff, 428, 815+yoff), 12, "#F7E9CC", "#D8C9AA", 3)

    # Neck and oversized friendly head.
    rounded(d, (325, 480+yoff, 395, 590+yoff), 25, "#F2BFA5")
    ellipse(d, (215, 235+yoff, 505, 575+yoff), "#F2BFA5")
    # Ears.
    ellipse(d, (190, 370+yoff, 260, 455+yoff), "#F2BFA5")
    ellipse(d, (460, 370+yoff, 530, 455+yoff), "#F2BFA5")
    ellipse(d, (211, 392+yoff, 240, 434+yoff), "#E99F91")
    ellipse(d, (480, 392+yoff, 509, 434+yoff), "#E99F91")

    # Hair cap and swept fringe silhouette.
    ellipse(d, (205, 195+yoff, 515, 410+yoff), "#63351F")
    d.polygon([(215,365+yoff),(225,280+yoff),(275,225+yoff),(340,215+yoff),
               (390,230+yoff),(455,205+yoff),(500,260+yoff),(490,355+yoff),
               (440,330+yoff),(405,375+yoff),(355,335+yoff),(305,385+yoff),
               (265,340+yoff)], fill="#63351F")
    # Hair highlight strokes.
    line(d, [(270,280+yoff),(325,245+yoff),(385,255+yoff)], "#875334", 10)
    line(d, [(375,280+yoff),(430,245+yoff),(465,270+yoff)], "#875334", 8)

    # Right arm: shoulder stays anchored while elbow and forearm swing
    # through a broad, readable wave. The palm turns with the forearm.
    shoulder = (455, 650+yoff)
    upper_angle = -1.02 + 0.10 * math.sin(t * math.tau * 1.25) * wave
    forearm_angle = -1.72 + 0.62 * math.sin(t * math.tau * 2.0) * wave
    upper_len, forearm_len = 100, 112
    elbow = (
        shoulder[0] + int(math.cos(upper_angle) * upper_len),
        shoulder[1] + int(math.sin(upper_angle) * upper_len),
    )
    wrist = (
        elbow[0] + int(math.cos(forearm_angle) * forearm_len),
        elbow[1] + int(math.sin(forearm_angle) * forearm_len),
    )
    line(d, [shoulder, elbow, wrist], "#F2BFA5", 34)
    ellipse(d, (wrist[0]-29, wrist[1]-29, wrist[0]+29, wrist[1]+29), "#F2BFA5")
    # Four separated fingers fan from the palm and flex subtly as it waves.
    palm_angle = forearm_angle - math.pi / 2
    for i in range(4):
        spread = (i - 1.5) * 0.22
        finger_angle = palm_angle + spread + 0.10 * math.sin(t * math.tau * 2.0 + i) * wave
        finger_len = 58 if i in (1, 2) else 50
        start = (wrist[0] + int(math.cos(palm_angle) * 10 * (i-1.5)),
                 wrist[1] + int(math.sin(palm_angle) * 10 * (i-1.5)))
        end = (start[0] + int(math.cos(finger_angle) * finger_len),
               start[1] + int(math.sin(finger_angle) * finger_len))
        line(d, [start, end], "#F2BFA5", 13)

    # Eyes, pupils, cheeks, nose and smile.
    blink_phase = (t * 2.2 + 0.9) % 3.6
    blink = (blink_phase < 0.11)
    for ex in (305, 415):
        if blink:
            line(d, [(ex-22, 390+yoff),(ex+22,390+yoff)], "#493024", 7)
        else:
            ellipse(d, (ex-25, 360+yoff, ex+25, 425+yoff), "#FFFDF6")
            ellipse(d, (ex-12, 375+yoff, ex+14, 415+yoff), "#603A25")
            ellipse(d, (ex-5, 380+yoff, ex+8, 402+yoff), "#211B18")
            ellipse(d, (ex-6, 380+yoff, ex+2, 389+yoff), "#FFFFFF")
    ellipse(d, (250, 435+yoff, 300, 462+yoff), "#EFA39A")
    ellipse(d, (420, 435+yoff, 470, 462+yoff), "#EFA39A")
    ellipse(d, (353, 430+yoff, 367, 443+yoff), "#E8A88F")
    # Friendly smile.
    line(d, [(335, 470+yoff),(360, 482+yoff),(385,470+yoff)], "#7A3D32", 6)
    return im


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output-dir", default="renders/piko-2d")
    p.add_argument("--seconds", type=float, default=8)
    p.add_argument("--fps", type=int, default=12)
    args = p.parse_args()
    seconds = max(5, min(args.seconds, 10))
    fps = max(12, min(args.fps, 24))
    count = int(seconds * fps)
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    for i in range(count):
        t = i / fps
        draw_piko(i, t, seconds).save(out / f"frame_{i:04d}.png", optimize=True)
    print(f"2D_RENDER_DONE frames={count} output={out}")


if __name__ == "__main__":
    main()
