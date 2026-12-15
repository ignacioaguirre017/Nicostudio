"""Automatic glitch finder for a story. Run it before pushing, then LOOK at everything it flags.

    python tools/qc.py stories/ep008.json [--video full] [--fps 15]

Writes qc/<id>/ with:
  report.txt            everything suspicious, shot by shot (read it all)
  <video>_<shot>.png    contact sheet: start / 25% / middle / 75% / end of every shot
  pop_<video>_<shot>_<n>.png     the two frames around a sudden jump (something popping / teleporting)
  touch_<video>_<shot>_<n>.png   a zoom on two characters whose drawings overlap (possible pass-through)

What it checks (it cannot judge taste, it points you at places to judge):
  1. POPS: the picture changes much more between two frames 1/fps apart than in the rest of the shot
     (an element appearing / jumping / a pose snapping). Expected jumps (shot start transitions, hits,
     flashes, camera-switch glitches, light_keys cuts, 'changes') are listed too, marked "expected?".
  2. TOUCHES: two actors' drawings overlap (one character passing through another, a head entering a
     head, a hand inside a body). Sometimes that is right (holding hands, an arm around shoulders) -
     decide for each one, and fix the ones that are not.
  3. OFF-FRAME / TINY: an actor mostly outside the frame or so small it can't be read.
  4. TIMING: estimated narration length vs shot length (lines that won't fit what is on screen).
  5. APPEARS (Dec 15): a piece of a character shows up between two frames 1/15 s apart in the MIDDLE of the
     picture, not attached to where it was a moment before and not entering from a frame edge (an arm that
     appears out of nothing, a body popping in). appear_*.png shows the two frames with the new piece in red.
  6. DETACHED (Dec 15): a character's drawing (drawn alone) falls apart into separate pieces inside the frame
     (a floating hand, a cut-off arm, a prop hovering away from the hand). detached_*.png colours each piece.
  7. HIDDEN (Dec 15): which part of each character is covered by the set (furniture, doors, seats, walls).
     hidden_*.png tints the covered part red on the real frame: check that the RIGHT thing covers it (a leg
     behind a table it stands behind = fine; a leg vanishing into a couch it sits on = glitch; a body covered
     by something that is really behind it = glitch). A character that ends up almost invisible is flagged.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
from PIL import Image, ImageDraw
from engine.scene import render_frame
from engine import fx


def est(shot):
    words = len((shot.get("line") or "").replace("*", "").split())
    v = words / 2.75 / shot.get("pace", 1.0) if words else 0.0
    return max(shot.get("min", 1.6), shot.get("lead", 0.25) + v + shot.get("pad", 0.35)), v


def small(img):
    return np.asarray(img.convert("L").resize((180, 320)), dtype=np.float32)


def expected_events(shot, dur):
    ev = []
    if shot.get("trans"):
        ev.append((0.0, 0.5 / dur + 0.02, "transition"))
    for at in shot.get("cam", {}).get("hits", []):
        ev.append((at, at + 0.1, "hit"))
    for at in shot.get("flash_at", []):
        ev.append((at, at + 0.1, "flash"))
    nv = shot.get("nightvision") or {}
    for at in nv.get("glitch", []):
        ev.append((at, at + 0.3 / dur + 0.02, "camera glitch"))
    for ins in (shot.get("inset") if isinstance(shot.get("inset"), list) else [shot.get("inset")] if shot.get("inset") else []):
        for k in ("from", "until", "off_at"):
            if k in ins:
                ev.append((ins[k] - 0.02, ins[k] + 0.25 / dur + 0.02, "inset " + k))
        for at in (ins.get("shot", {}).get("nightvision") or {}).get("glitch", []):
            ev.append((at, at + 0.3 / dur + 0.02, "inset glitch"))
    keys = shot.get("light_keys", [])
    for (p0, v0), (p1, v1) in zip(keys, keys[1:]):
        if abs(v1 - v0) > 0.2 and p1 - p0 < 0.1:
            ev.append((p0, p1 + 0.03, "light cut"))
    for ch in shot.get("changes", []):
        ev.append((ch["at"] - 0.02, ch["at"] + 0.04, "changes"))
    if shot.get("freeze"):
        ev.append((shot["freeze"].get("from", 0), shot["freeze"].get("from", 0) + 0.12, "freeze"))
    for o in shot.get("overlay", []):
        if "from" in o:
            ev.append((o["from"] - 0.01, o["from"] + 0.1, "overlay in"))
        for m in o.get("msgs", []):
            if len(m) > 2:
                ev.append((m[-1] - 0.01, m[-1] + 0.08, "message in"))
    return ev


def actor_masks(spec, t, p, lt, dur):
    out = []
    for group in ("actors", "front_actors", "top_actors"):
        for i, a in enumerate(spec.get(group, [])):
            img = render_frame(spec, t, p, lt=lt, dur=dur, ss=1, only_actor=(group, i))
            m = np.asarray(img.convert("L")) > 8
            out.append((f"{group}[{i}] {a.get('who')}", m))
    return out


def _small_mask(img):
    return np.asarray(img.convert("L").resize((360, 640))) > 8


def _edge(bbox, w=360, h=640, m=3):
    y0, x0, y1, x1 = bbox
    return x0 <= m or y0 <= m or x1 >= w - 1 - m or y1 >= h - 1 - m


def _tag(ev, p0, p1):
    return [e[2] for e in ev if e[0] - 0.01 <= p1 and p0 <= e[1]]


def appear_and_detached(shot, T, dur, fps, out, vname, si, rep, ev):
    """APPEARS + DETACHED for every actor of the shot (each drawn alone, so nothing else hides it)."""
    from scipy import ndimage
    n = max(6, int(dur * fps))
    groups = [(g, i, a) for g in ("actors", "front_actors", "top_actors") for i, a in enumerate(shot.get(g, []))]
    na = nd = 0
    for g, i, a in groups:
        name = f"{g}[{i}] {a.get('who')}"
        prev, prev_img = None, None
        shown_app = shown_det = 0
        det_ps = []
        for k in range(n + 1):
            p = k / n
            img = render_frame(shot, T + p * dur, p, lt=p * dur, dur=dur, ss=1, only_actor=(g, i))
            m = _small_mask(img)
            if prev is not None and m.sum() > 0:
                near = ndimage.binary_dilation(prev, iterations=6) if prev.any() else prev
                new = m & ~near
                if new.sum() > 60:
                    lab, nl = ndimage.label(new)
                    for j, sl in enumerate(ndimage.find_objects(lab)):
                        if sl is None:
                            continue
                        size = int((lab[sl] == j + 1).sum())
                        bbox = (sl[0].start, sl[1].start, sl[0].stop - 1, sl[1].stop - 1)
                        grew = int(m.sum()) - int(prev.sum())  # a part that just moved fast keeps the area the same
                        big = size > 60 + 0.12 * int(prev.sum())  # large compared with what was already there
                        if big and not _edge(bbox) and grew >= 0.5 * size:
                            tag = _tag(ev, (k - 1) / n, p)
                            na += 1
                            rep.append(f"   APPEARS {name} at p={(k - 1) / n:.2f}->{p:.2f}: a {size * 4} px piece appears in the middle"
                                       f" of the frame (x{bbox[1] * 2}-{bbox[3] * 2} y{bbox[0] * 2}-{bbox[2] * 2})"
                                       + (f"  expected? {', '.join(tag)}" if tag else "  <-- where does it come from? show it entering")
                                       + f" -> appear_{vname}_{si:02d}_{na}.png")
                            if shown_app < 4:
                                shown_app += 1
                                full = render_frame(shot, T + p * dur, p, lt=p * dur, dur=dur, ss=1)
                                before = render_frame(shot, T + (k - 1) / n * dur, (k - 1) / n, lt=(k - 1) / n * dur, dur=dur, ss=1)
                                red = Image.new("RGB", full.size, (255, 0, 0))
                                mk = Image.fromarray((new * 255).astype(np.uint8)).resize(full.size)
                                after = Image.composite(Image.blend(full, red, 0.6), full, mk)
                                pair = Image.new("RGB", (540, 480))
                                pair.paste(before.resize((270, 480)), (0, 0))
                                pair.paste(after.resize((270, 480)), (270, 0))
                                ImageDraw.Draw(pair).text((4, 4), f"{name} p={p:.2f}", fill=(255, 255, 0))
                                pair.save(os.path.join(out, f"appear_{vname}_{si:02d}_{na}.png"))
                            break
            # detached pieces (checked on 6 moments of the shot)
            if k in {int(n * q) for q in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)} and m.any():
                lab, nl = ndimage.label(ndimage.binary_closing(m, iterations=1))
                objs = [sl for sl in ndimage.find_objects(lab) if sl is not None]
                sizes = [int((lab[sl] == j + 1).sum()) for j, sl in enumerate(objs)]
                pieces = [(sz, (sl[0].start, sl[1].start, sl[0].stop - 1, sl[1].stop - 1))
                          for sz, sl in zip(sizes, objs) if sz > 25]
                loose = [pc for pc in pieces if not _edge(pc[1])]
                if len(pieces) > 1 and loose:
                    det_ps.append(p)
                    if shown_det < 2:
                        shown_det += 1
                        nd += 1
                        full = render_frame(shot, T + p * dur, p, lt=p * dur, dur=dur, ss=1)
                        cols = [(255, 60, 60), (60, 200, 255), (255, 220, 40), (120, 255, 120), (255, 120, 255)]
                        over = full.copy()
                        for j in range(nl):
                            mk = Image.fromarray(((lab == j + 1) * 255).astype(np.uint8)).resize(full.size)
                            over = Image.composite(Image.blend(over, Image.new("RGB", full.size, cols[j % 5]), 0.55), over, mk)
                        pair = Image.new("RGB", (540, 480))
                        pair.paste(img.resize((270, 480)), (0, 0))
                        pair.paste(over.resize((270, 480)), (270, 0))
                        ImageDraw.Draw(pair).text((4, 4), f"{name} p={p:.2f} {len(pieces)} pieces", fill=(255, 255, 0))
                        pair.save(os.path.join(out, f"detached_{vname}_{si:02d}_{nd}.png"))
            prev = m
        if det_ps:
            rep.append(f"   DETACHED {name}: drawn alone it falls into separate pieces at p={', '.join(f'{q:.2f}' for q in det_ps)}"
                       f" - a floating hand / arm / prop? (an eye glow or two feet coming in from the frame edge can be fine)"
                       f" -> detached_{vname}_{si:02d}_*.png")


def hidden_check(shot, T, dur, out, vname, si, rep):
    """HIDDEN: what part of each actor the set (and the other actors) cover, tinted red on the real frame."""
    nh = 0
    for g in ("actors", "front_actors", "top_actors"):
        for i, a in enumerate(shot.get(g, [])):
            name = f"{g}[{i}] {a.get('who')}"
            fracs = []
            worst = None
            for p in (0.1, 0.5, 0.9):
                alone = render_frame(shot, T + p * dur, p, lt=p * dur, dur=dur, ss=1, only_actor=(g, i))
                m = np.asarray(alone.convert("L")) > 8
                if m.sum() < 200:
                    continue
                spec2 = json.loads(json.dumps(shot))
                spec2[g][i]["until"] = -1.0
                for chg in spec2.get("changes", []):
                    key = {"actors": "actor", "front_actors": "front_actor"}.get(g)
                    if key and chg.get(key) == i:
                        chg["set"]["until"] = -1.0
                full = render_frame(shot, T + p * dur, p, lt=p * dur, dur=dur, ss=1)
                without = render_frame(spec2, T + p * dur, p, lt=p * dur, dur=dur, ss=1)
                diff = np.abs(np.asarray(full, np.int16) - np.asarray(without, np.int16)).sum(axis=2) > 24
                vis = (diff & m).sum() / m.sum()
                fracs.append((p, vis))
                hid = m & ~diff
                if worst is None or vis < worst[1]:
                    worst = (p, vis, full, hid)
            if not fracs or worst is None:
                continue
            minvis = min(v for _, v in fracs)
            if minvis < 0.93:
                nh += 1
                p, vis, full, hid = worst
                mk = Image.fromarray((hid * 255).astype(np.uint8))
                over = Image.composite(Image.blend(full, Image.new("RGB", full.size, (255, 0, 0)), 0.55), full, mk)
                pair = Image.new("RGB", (540, 480))
                pair.paste(full.resize((270, 480)), (0, 0))
                pair.paste(over.resize((270, 480)), (270, 0))
                ImageDraw.Draw(pair).text((4, 4), f"{name} p={p:.2f} visible {vis:.0%}", fill=(255, 255, 0))
                pair.save(os.path.join(out, f"hidden_{vname}_{si:02d}_{nh}.png"))
                flag = "  <-- ALMOST INVISIBLE" if minvis < 0.2 else ""
                rep.append(f"   HIDDEN {name}: only {minvis:.0%} visible at worst (p={p:.2f}) - is the RIGHT thing in front of it?"
                           f" (red = covered){flag} -> hidden_{vname}_{si:02d}_{nh}.png")


def sub_specs(shot):
    """The shot itself plus every inset feed (they have their own actors)."""
    yield "main", shot
    ins = shot.get("inset")
    for j, i in enumerate(ins if isinstance(ins, list) else [ins] if ins else []):
        yield f"inset{j}", i["shot"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--video")
    ap.add_argument("--fps", type=float, default=15)
    ap.add_argument("--shots", help="only these shot numbers, e.g. 3,7,12 (fast re-check after a fix)")
    a = ap.parse_args()
    story = json.load(open(a.story))
    out = os.path.join("qc", story["id"])
    import shutil
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out, exist_ok=True)
    rep = []
    for vname, video in story["videos"].items():
        if a.video and vname != a.video:
            continue
        T = 0.0
        total = sum(est(s)[0] for s in video["shots"])
        rep.append(f"\n===== {vname}: {len(video['shots'])} shots, about {total:.1f} s =====")
        only = {int(x) for x in a.shots.split(",")} if a.shots else None
        for si, shot in enumerate(video["shots"]):
            dur, vd = est(shot)
            if only is not None and si not in only:
                T += dur
                continue
            rep.append(f"\n-- shot {si} [{shot['set']}] {dur:.1f}s  \"{(shot.get('line') or '')[:70]}\"")
            if vd > dur - shot.get("lead", 0.25) + 0.01:
                rep.append("   TIMING: the line is longer than the shot")
            if vd and vd < dur * 0.35 and dur > 4:
                rep.append("   TIMING: long shot with a very short line - is there enough happening on screen?")
            # contact sheet
            tiles = []
            for p in (0.02, 0.25, 0.5, 0.75, 0.98):
                cap = None
                if shot.get("line") and not shot.get("no_caption"):
                    ch = fx.chunk_line(shot["line"]); cap = ch[min(len(ch) - 1, int(p * len(ch)))]
                tiles.append(render_frame(shot, T + p * dur, p, cap, 1.0, lt=p * dur, dur=dur, ss=2 if cap else 1).resize((270, 480)))
            sheet = Image.new("RGB", (270 * 5, 480))
            for k, tl in enumerate(tiles):
                sheet.paste(tl, (270 * k, 0))
            sheet.save(os.path.join(out, f"{vname}_{si:02d}.png"))
            # pops
            n = max(3, int(dur * a.fps))
            frames, diffs = [], []
            prev = None
            for k in range(n + 1):
                p = k / n
                img = render_frame(shot, T + p * dur, p, lt=p * dur, dur=dur, ss=1)
                cur = small(img)
                frames.append(img)
                if prev is not None:
                    diffs.append(float(np.mean(np.abs(cur - prev))))
                prev = cur
            med = float(np.median(diffs)) if diffs else 0.0
            ev = expected_events(shot, dur)
            npop = 0
            for k, dv in enumerate(diffs):
                if dv > max(4.0, 3.0 * med + 2.0):
                    p0, p1 = k / n, (k + 1) / n
                    tag = [e[2] for e in ev if e[0] - 0.01 <= p1 and p0 <= e[1]]
                    npop += 1
                    rep.append(f"   POP at p={p0:.2f}->{p1:.2f} (change {dv:.1f}, usual {med:.1f})"
                               + (f"  expected? {', '.join(tag)}" if tag else "  <-- UNEXPLAINED: look at it"))
                    if not tag and npop <= 6:
                        pair = Image.new("RGB", (540, 480))
                        pair.paste(frames[k].resize((270, 480)), (0, 0))
                        pair.paste(frames[k + 1].resize((270, 480)), (270, 0))
                        pair.save(os.path.join(out, f"pop_{vname}_{si:02d}_{npop}.png"))
            appear_and_detached(shot, T, dur, a.fps, out, vname, si, rep, ev)
            hidden_check(shot, T, dur, out, vname, si, rep)
            # touches (summarised per pair: when, how much, and a zoom at the worst moment)
            ntouch = 0
            for tag, spec in sub_specs(shot):
                pairs = {}
                for k in range(21):
                    p = k / 20
                    masks = actor_masks(spec, T + p * dur, p, p * dur, dur)
                    for name, m in masks:
                        area = int(m.sum())
                        if 0 < area < 900 and k in (0, 10, 20):
                            rep.append(f"   TINY ({tag}) {name} at p={p:.2f}: only {area} px - readable?")
                    for i in range(len(masks)):
                        for j in range(i + 1, len(masks)):
                            ov = masks[i][1] & masks[j][1]
                            c = int(ov.sum())
                            if c > 40:
                                key = (masks[i][0], masks[j][0])
                                ys, xs = np.where(ov)
                                rec = pairs.setdefault(key, {"ps": [], "max": 0})
                                rec["ps"].append(p)
                                if c > rec["max"]:
                                    rec.update(max=c, p=p, cx=int(xs.mean()), cy=int(ys.mean()),
                                               x0=int(xs.min()), y0=int(ys.min()), x1=int(xs.max()), y1=int(ys.max()))
                for (n1, n2), rec in pairs.items():
                    ntouch += 1
                    rep.append(f"   TOUCH ({tag}) {n1} x {n2}: p={min(rec['ps']):.2f}-{max(rec['ps']):.2f}, worst {rec['max']} px"
                               f" at p={rec['p']:.2f} (area x{rec['x0']}-{rec['x1']} y{rec['y0']}-{rec['y1']})"
                               f" -> touch_{vname}_{si:02d}_{ntouch}.png: real contact / correct layering, or passing through?")
                    p = rec["p"]
                    full = render_frame(spec, T + p * dur, p, lt=p * dur, dur=dur, ss=1)
                    cx, cy = rec["cx"], rec["cy"]
                    box = (max(0, cx - 140), max(0, cy - 140), min(720, cx + 140), min(1280, cy + 140))
                    crop = full.crop(box).resize((480, 480))
                    ImageDraw.Draw(crop).text((6, 6), f"{tag} {n1} x {n2} p={p:.2f}", fill=(255, 255, 0))
                    crop.save(os.path.join(out, f"touch_{vname}_{si:02d}_{ntouch}.png"))
            T += dur
    open(os.path.join(out, "report.txt"), "w").write("\n".join(rep) + "\n")
    print("\n".join(rep))
    print(f"\nwrote {out}/ (contact sheets, pop_*.png, touch_*.png, report.txt)")


if __name__ == "__main__":
    main()
