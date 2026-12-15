import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
ASSETS = os.path.join(ROOT, "results", "assets")
for d in (OUT, ASSETS):
    os.makedirs(d, exist_ok=True)

"""Supplementary video: thermal-time growth and camera-elevation sweep.

Phase A  one canopy grows on the thermal-time clock (t = 250 -> 1150 degC d),
         nadir camera, left = what the camera sees, right = which open bolls
         it can see; the footer carries t, the number of open bolls, V, T, OB.
Phase B  the same canopy (half of the bolls open) with the camera tilting from
         nadir to 15 deg along the rows: OB runs from 0.30 to 1.51.

Frames are supersampled 2x and box-filtered, so the panels are smooth while
every displayed number still comes from the instance-ID buffer (as in the paper:
the metric is computed on the full-resolution buffer, the picture is resampled).

    python experiments/E08_supplementary_video/run.py            # all frames
    python experiments/E08_supplementary_video/run.py --test     # 3 stills only
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from cotton.plotstyle import use_paper_style
from scripts.fieldcal import read_field, field_params
from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id, openness_metrics

RES = 840          # supersampled panel resolution (2x the 420 px panel)
PANEL = 420
W, H = 960, 540
FPS = 12
DIST = 1.60
T_START, T_MID, T_END = 250.0, 900.0, 1150.0
N_A1, N_A2, N_B = 44, 100, 36          # frames: growth, boll opening, elevation sweep
PALETTE = {"stem": (0.42, 0.31, 0.18), "branch": (0.50, 0.37, 0.22),
           "leaf": (0.16, 0.36, 0.12)}
BG = (0.97, 0.97, 0.96)

use_paper_style()


# --------------------------------------------------------------------------- #
# painting
# --------------------------------------------------------------------------- #
def colour_of(organ):
    if organ.kind == "boll":
        return (0.96, 0.95, 0.90) if organ.stage == 3 else (0.62, 0.72, 0.34)
    return PALETTE.get(organ.kind, (0.5, 0.5, 0.5))


def depth_shading(rgb, zbuf, strength=0.55, light=(-0.35, -0.45, 0.82)):
    """Cheap normal from the depth gradient: gives the flat colours some relief."""
    z = np.where(np.isfinite(zbuf), zbuf, np.nan)
    gy, gx = np.gradient(np.nan_to_num(z, nan=np.nanmedian(z)))
    scale = 0.002 * np.nanmax(np.abs(z)) if np.isfinite(z).any() else 1.0
    n = np.dstack([-gx / scale, -gy / scale, np.ones_like(gx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9
    L = np.array(light) / np.linalg.norm(light)
    lam = np.clip(n @ L, 0, 1)
    shade = (1 - strength) + strength * (0.35 + 0.9 * lam)
    out = np.clip(rgb * shade[..., None], 0, 1)
    return np.where(np.isfinite(zbuf)[..., None], out, rgb)


def paint_rgb(organs, idb, zbuf):
    rgb = np.ones((RES, RES, 3)) * BG
    for i, o in enumerate(organs[: idb.max() + 1]):
        m = idb == i
        if m.any():
            rgb[m] = colour_of(o)
    return depth_shading(rgb, zbuf)


def paint_visible(organs, idb):
    """Everything grey except the open bolls the camera can actually see."""
    out = np.ones((RES, RES, 3)) * 0.97
    for i, o in enumerate(organs[: idb.max() + 1]):
        m = idb == i
        if not m.any():
            continue
        out[m] = (0.98, 0.56, 0.06) if (o.kind == "boll" and o.stage == 3) \
            else (0.72, 0.72, 0.72)
    return out


def box2(img):
    """840 -> 420 by 2x2 box averaging (exact, fast)."""
    return img.reshape(PANEL, 2, PANEL, 2, 3).mean(axis=(1, 3)).clip(0, 1)


# --------------------------------------------------------------------------- #
# frame figure (created once, updated in place)
# --------------------------------------------------------------------------- #
def make_figure():
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    fig.patch.set_facecolor("white")
    axL = fig.add_axes([24 / W, 81 / H, PANEL / W, PANEL / H])
    axR = fig.add_axes([516 / W, 81 / H, PANEL / W, PANEL / H])
    for ax in (axL, axR):
        ax.set_axis_off()
    imL = axL.imshow(np.zeros((PANEL, PANEL, 3)), interpolation="nearest")
    imR = axR.imshow(np.zeros((PANEL, PANEL, 3)), interpolation="nearest")
    head = fig.text(0.025, 0.985, "", fontsize=12, va="top", ha="left")
    line1 = fig.text(0.025, 0.085, "", fontsize=11, va="bottom", ha="left")
    line2 = fig.text(0.025, 0.035, "", fontsize=11, va="bottom", ha="left")
    return dict(fig=fig, imL=imL, imR=imR, head=head, line1=line1, line2=line2)


ART = make_figure()


def draw_frame(rgb, vis, head, l1, l2, c2):
    a = ART
    a["imL"].set_data(box2(rgb))
    a["imR"].set_data(box2(vis))
    a["head"].set_text(head)
    a["line1"].set_text(l1)
    a["line2"].set_text(l2)
    a["line2"].set_color(c2)
    a["fig"].canvas.draw()
    img = np.asarray(a["fig"].canvas.buffer_rgba())[..., :3]
    return np.ascontiguousarray(img).copy()


# --------------------------------------------------------------------------- #
# one model state -> one frame
# --------------------------------------------------------------------------- #
def frame_at(p, tt, el, az, phase):
    org = build_canopy(p, tt)
    tris, tri = to_triangles(org)
    h = max(o.verts[:, 2].max() for o in org)
    tgt = np.array([0.0, 0.0, h * 0.55])
    cam = pose_grid([az], [el], [DIST], tgt)[0]
    idb, zbuf, cov = render_id(tris, tri, cam, RES, RES)
    m = openness_metrics(org, cov)
    n_boll = sum(1 for o in org if o.kind == "boll")
    n_open = sum(1 for o in org if o.kind == "boll" and o.stage == 3)
    ob = None if m is None else m["OB"]
    if m is None:
        T = V = 0.0
    else:
        T, V = m["T"], m["V"]
    if phase == "growth":
        head = ("One modelled canopy grows on a thermal-time clock, nadir view: "
                "render (left), open bolls it can see (right)")
        l1 = ("t = %4.0f $^\\circ$C d     open bolls %d / %d     "
              "T = %.3f     V = %.3f" % (tt, n_open, n_boll, T, V))
    else:
        head = ("The same canopy with half of the bolls open, camera tilting "
                "from nadir to 15$^\\circ$ along the rows")
        l1 = ("t = %4.0f $^\\circ$C d     elevation %2.0f$^\\circ$ along the rows     "
              "T = %.3f     V = %.3f" % (tt, el, T, V))
    if ob is None or not np.isfinite(ob) or n_open == 0:
        c2 = "0.35"
        l2 = "OB =  -    no open boll is visible yet"
    else:
        if ob < 1:
            c2, w = "#b03030", "under-estimated %.1f$\\times$" % (1.0 / ob)
        else:
            c2, w = "#b03030", "over-estimated %.1f$\\times$" % ob
        if abs(np.log(ob)) < 0.06:
            c2, w = "#1f7a1f", "close to unbiased"
        l2 = "OB = %.2f    openness %s" % (ob, w)
    return draw_frame(paint_rgb(org, idb, zbuf), paint_visible(org, idb),
                      head, l1, l2, c2)


def schedule():
    """(tt, elevation, azimuth, phase) for every frame."""
    out = []
    for k in range(N_A1):
        u = k / max(N_A1 - 1, 1)
        out.append((T_START + u * (T_MID - T_START), 90.0, 0.0, "growth"))
    for k in range(N_A2):
        u = k / max(N_A2 - 1, 1)
        out.append((T_MID + u * (T_END - T_MID), 90.0, 0.0, "growth"))
    for k in range(N_B):
        u = k / max(N_B - 1, 1)
        s = u * u * (3 - 2 * u)                      # smoothstep
        out.append((T_END, 90.0 - 75.0 * s, 0.0, "sweep"))
    return out


def main():
    test = "--test" in sys.argv
    f = read_field(DATA)
    p = field_params(f)
    sched = schedule()
    if test:
        picks = [0, N_A1 + 60, len(sched) - 1]
        for i in picks:
            tt, el, az, ph = sched[i]
            img = frame_at(p, tt, el, az, ph)
            from PIL import Image
            Image.fromarray(img).save(os.path.join(OUT, f"test_{i:03d}.png"))
        print("-> test frames in", OUT)
        return

    reps = []
    for i, (tt, el, az, ph) in enumerate(sched):
        img = frame_at(p, tt, el, az, ph)
        reps.append(img)
        if i % 20 == 0:
            print(f"  frame {i + 1}/{len(sched)}  t={tt:.0f} el={el:.0f}", flush=True)
    frames = np.stack(reps)
    print("frames", frames.shape)

    from PIL import Image
    ims = [Image.fromarray(x) for x in frames]
    gif = os.path.join(OUT, "supp_video.gif")
    ims[0].save(gif, save_all=True, append_images=ims[1:], duration=int(1000 / FPS),
                loop=0, optimize=True, disposal=2)
    print("->", gif, "%.1f MB" % (os.path.getsize(gif) / 1e6))

    import cv2
    mp4 = os.path.join(OUT, "supp_video.mp4")
    vw = cv2.VideoWriter(mp4, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    for x in frames:
        vw.write(cv2.cvtColor(x, cv2.COLOR_RGB2BGR))
    vw.release()
    print("->", mp4, "%.1f MB" % (os.path.getsize(mp4) / 1e6))

    poster = os.path.join(ASSETS, "growth_to_halfopen_poster.png")
    Image.fromarray(frames[N_A1 + N_A2 - 1]).save(poster)
    print("->", poster)


if __name__ == "__main__":
    main()
