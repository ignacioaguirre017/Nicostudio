import re
"""Render one episode (all of its videos) from a story JSON.

    python render.py stories/ep001.json [--only part1] [--preview]

Each video is a list of shots. A shot's length comes from its narration line
(plus padding), so picture, voice, captions and sound always stay in sync.
"""
import argparse, json, os, subprocess, sys
import numpy as np
import soundfile as sf

from engine.draw import W, H
from engine.scene import render_frame
from engine import fx
from audio import tts, sfx
from audio.sfx import SR

FPS = 30
OUT_W, OUT_H = 1080, 1920
MIN_LEN = 62.0  # TikTok pays only for videos longer than 1 minute


def plan_video(video, narrator="narrator"):
    """Synthesize voice lines and compute shot timings."""
    t = 0.0
    plan = []
    for shot in video["shots"]:
        lead = shot.get("lead", 0.25)
        voice = None
        if shot.get("line"):
            voice = tts.speak(shot["line"], shot.get("voice") or narrator)
            pace = shot.get("pace", 1.0)  # narrator rhythm for this shot: >1 faster (chases), <1 slower (dread)
            if abs(pace - 1.0) > 0.01:
                voice = tts._tempo(voice, pace)
        vdur = len(voice) / SR if voice is not None else 0.0
        dur = max(shot.get("min", 1.6), lead + vdur + shot.get("pad", 0.35))
        plan.append(dict(shot=shot, start=t, dur=dur, voice=voice, vdur=vdur, lead=lead))
        t += dur
    total = t
    if total < MIN_LEN:  # spread extra breathing room across shots so the video passes 1 minute
        extra = MIN_LEN - total
        each = min(1.2, extra / len(plan))
        t = 0.0
        for p in plan:
            p["start"] = t
            p["dur"] += each
            t += p["dur"]
        plan[-1]["dur"] += max(0.0, MIN_LEN - t)
        total = max(MIN_LEN, t)
    return plan, total


def build_audio(plan, total, out_path, dark=1.0):
    n = int((total + 0.5) * SR)
    voice = np.zeros(n)
    fxbus = np.zeros(n)

    def put(bus, x, at, gain=1.0):
        i0 = int(at * SR)
        if i0 < 0:  # a sound that starts before the video: keep the part that is heard
            x, i0 = x[-i0:], 0
        if i0 >= n or len(x) == 0:
            return
        j = min(n, i0 + len(x))
        bus[i0:j] += x[: j - i0] * gain

    for p in plan:
        if p["voice"] is not None:
            put(voice, p["voice"], p["start"] + p["lead"], 1.0)
        for item in p["shot"].get("sfx", []):
            name, at = item[0], item[1]
            kw = dict(item[2]) if len(item) > 2 else {}
            gain = kw.pop("gain", 0.7)
            x = sfx.SFX[name](**kw)
            put(fxbus, x, p["start"] + at, gain)
    bed = sfx.drone(total + 0.5, dark)[:n] * 0.9
    # duck the ambience under the voice
    envv = np.convolve(np.abs(voice), np.ones(int(0.2 * SR)) / int(0.2 * SR), mode="same")
    duck = 1.0 - 0.55 * np.clip(envv * 8, 0, 1)
    mix = voice * 0.95 + fxbus * 0.75 + bed * duck
    mix = np.tanh(mix * 1.1) * 0.95
    sf.write(out_path, mix.astype(np.float32), SR)


def caption_at(p, lt):
    """Which caption chunk is showing at local time lt within the shot."""
    line = p["shot"].get("line")
    if not line or p["shot"].get("no_caption"):
        return None, 1.0
    chunks = fx.chunk_line(line)
    if lt < p["lead"] - 0.05:
        return None, 1.0
    lens = [len(cname.replace("*", "")) + 3 for cname in chunks]
    tot = sum(lens)
    acc = p["lead"]
    for cname, ln in zip(chunks, lens):
        d = p["vdur"] * ln / tot
        if lt < acc + d or cname is chunks[-1]:
            k = min(1.0, (lt - acc) / 0.12)
            return cname, k
        acc += d
    return chunks[-1], 1.0


def render_video(video, out_dir, name, preview=False, narrator="narrator"):
    os.makedirs(out_dir, exist_ok=True)
    plan, total = plan_video(video, narrator)
    tts.unload()
    wav = os.path.join(out_dir, f"{name}.wav")
    build_audio(plan, total, wav)
    silent = os.path.join(out_dir, f"{name}_video.mp4")
    fps = 12 if preview else FPS
    size = (540, 960) if preview else (OUT_W, OUT_H)
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{size[0]}x{size[1]}", "-r", str(fps), "-i", "-", "-c:v", "libx264",
                             "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", silent],
                            stdin=subprocess.PIPE)
    from PIL import Image
    nframes = int(total * fps)
    pi = 0
    for i in range(nframes):
        t = i / fps
        while pi < len(plan) - 1 and t >= plan[pi]["start"] + plan[pi]["dur"]:
            pi += 1
        p = plan[pi]
        lt = t - p["start"]
        prog = min(1.0, lt / p["dur"])
        cap, k = caption_at(p, lt)
        img = render_frame(p["shot"], t, prog, cap, k, lt=lt, dur=p["dur"])
        proc.stdin.write(img.resize(size, Image.LANCZOS).tobytes())
    proc.stdin.close()
    proc.wait()
    final = os.path.join(out_dir, f"{name}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", final], check=True)
    os.remove(silent)
    os.remove(wav)
    return final, total, plan


def youtube_part1(part1):
    """YouTube copy of Part 1: votes are decided on TikTok, so it asks "What would you do?" instead of
    "Comment A or B" (the ending follows on YouTube the next day)."""
    import copy
    v = copy.deepcopy(part1)
    last = v["shots"][-1]
    if last.get("line"):
        last["line"] = re.sub(r"\s*\*?Comment\b[^.!?]*\bA\b[^.!?]*\bB\b[^.!?]*[.!?]?\*?", " What would *you* do?",
                              last["line"], flags=re.I).strip()
        if "What would" not in last["line"]:
            last["line"] = last["line"].rstrip() + " What would *you* do?"
    for o in last.get("overlay", []) or []:
        if o.get("type") == "choice_clock":
            o["cta"] = "WHAT WOULD YOU DO?"
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--only")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--out", default="out")
    a = ap.parse_args()
    story = json.load(open(a.story))
    ep_dir = os.path.join(a.out, story["id"])
    meta = {"id": story["id"], "title": story["title"], "videos": {}}
    videos = dict(story["videos"])
    if "part1" in videos and "part1_yt" not in videos:
        videos["part1_yt"] = youtube_part1(videos["part1"])
    for name, video in videos.items():
        if a.only and name != a.only:
            continue
        path, total, _ = render_video(video, ep_dir, name, a.preview, story.get("narrator", "narrator"))
        meta["videos"][name] = {"file": os.path.basename(path), "seconds": round(total, 1),
                                "title": video.get("title"), "description": video.get("description")}
        print(f"{name}: {path} ({total:.1f}s)", flush=True)
    json.dump(meta, open(os.path.join(ep_dir, "meta.json"), "w"), indent=2)


if __name__ == "__main__":
    main()
