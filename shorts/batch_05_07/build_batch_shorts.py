#!/usr/bin/env python3
"""Hybrid Photorealistic Cinema Pipeline for The Wealth Desk 3-Short Batch:
  - short05: Trading Math — The 50% Loss Trap (F-minor heartbeat, rain + terminal HUD)
  - short06: Money Flow — Poor vs Middle vs Wealthy ($1,000) (C-minor groove, liquid bubbles + flow HUD)
  - short07: Exponential Growth — Penny Doubled 30 Days (D-major crescendo, gold dust + Day 1->30 ticker)

Usage:
  python3 build_batch_shorts.py --preview   # Synth audio + render 4 QA preview PNGs per Short
  python3 build_batch_shorts.py --render    # Render full 1080x1920 @ 24fps MP4s + <14 MB email copies
"""

import asyncio
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import edge_tts
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import butter, sosfilt

BASE = Path(__file__).parent
W, H, FPS, SR = 1080, 1920, 24, 44100

HOSTS = {
    "maya":   {"name": "MAYA",   "voice": "en-US-AvaMultilingualNeural",  "color": "#34d399", "rate": "+11%", "pitch": "+1Hz"},
    "aarav":  {"name": "AARAV",  "voice": "en-US-ChristopherNeural",      "color": "#60a5fa", "rate": "+10%", "pitch": "-2Hz"},
    "elena":  {"name": "ELENA",  "voice": "en-US-EmmaMultilingualNeural", "color": "#fb923c", "rate": "+9%",  "pitch": "+1Hz"},
    "vikram": {"name": "VIKRAM", "voice": "en-US-BrianMultilingualNeural","color": "#fbbf24", "rate": "+6%",  "pitch": "-4Hz"},
}

FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
FONT_PATH = next((p for p in FONT_PATHS if Path(p).exists()), FONT_PATHS[0])
FONT_CACHE: dict[int, ImageFont.FreeTypeFont] = {}


def get_font(sz: int) -> ImageFont.FreeTypeFont:
    if sz not in FONT_CACHE:
        FONT_CACHE[sz] = ImageFont.truetype(FONT_PATH, sz)
    return FONT_CACHE[sz]


def decode_mono(path: Path) -> np.ndarray:
    raw = subprocess.check_output([
        "ffmpeg", "-y", "-i", str(path), "-f", "f32le", "-acodec", "pcm_f32le",
        "-ac", "1", "-ar", str(SR), "-loglevel", "error", "pipe:1"
    ])
    return np.frombuffer(raw, dtype=np.float32).copy()


def write_wav(path: Path, left: np.ndarray, right: np.ndarray) -> None:
    st = np.clip(np.stack([left, right], axis=1), -0.99, 0.99)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((st * 32767.0).astype(np.int16).tobytes())


async def synth_line(audio_dir: Path, line: dict, idx: int) -> tuple[Path, list[dict]]:
    cfg = HOSTS[line["speaker"]]
    mp3 = audio_dir / f"{idx:02d}_{line['speaker']}.mp3"
    comm = edge_tts.Communicate(
        line["text"], voice=cfg["voice"], rate=cfg["rate"], pitch=cfg["pitch"], boundary="WordBoundary"
    )
    words = []
    with open(mp3, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"word": ch["text"], "offset": ch["offset"] / 1e7, "duration": ch["duration"] / 1e7})
    return mp3, words


def synth_unique_score(short_id: str, dur_s: float) -> tuple[np.ndarray, np.ndarray]:
    n = int(math.ceil(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / SR
    l = np.zeros(n, dtype=np.float64)
    r = np.zeros(n, dtype=np.float64)

    if short_id == "short05":
        # Tense F-minor heartbeat electronic pulse (108 BPM)
        beat_s = 60.0 / 108.0
        notes = [87.31, 69.30, 77.78, 65.41]  # F, Db, Eb, C
        for b in range(int(math.ceil(dur_s / (beat_s / 2)))):
            t0 = b * (beat_s / 2)
            i0 = int(t0 * SR); i1 = min(n, int((t0 + beat_s * 0.45) * SR))
            if i0 >= n: break
            lt = np.arange(i1 - i0) / SR
            f = notes[(b // 8) % 4]
            sub = 0.65 * np.sin(2 * np.pi * f * lt) * np.exp(-lt * 6.0)
            if b % 4 == 0:
                kf = 105.0 * np.exp(-lt * 22) + 38.0
                sub += 0.75 * np.sin(2 * np.pi * np.cumsum(kf) / SR) * np.exp(-lt * 11)
            tick = 0.14 * np.sin(2 * np.pi * (f * 4) * lt) * np.exp(-lt * 18) if b % 2 == 1 else 0
            l[i0:i1] += sub + tick * 0.7
            r[i0:i1] += sub + tick * 1.0
        l += 0.10 * np.sin(2 * np.pi * 174.61 * t)
        r += 0.10 * np.sin(2 * np.pi * 207.65 * t)
        cutoff = 1500.0
    elif short_id == "short06":
        # Sleek C-minor neo-soul lo-fi groove (96 BPM)
        bar_s = 2.5
        chords = [
            [130.81, 155.56, 196.00, 233.08],
            [116.54, 146.83, 174.61, 233.08],
            [103.83, 130.81, 155.56, 196.00],
            [98.00,  146.83, 174.61, 220.00],
        ]
        for b in range(int(math.ceil(dur_s / (bar_s / 4)))):
            t0 = b * (bar_s / 4)
            i0 = int(t0 * SR); i1 = min(n, int((t0 + bar_s * 0.72) * SR))
            if i0 >= n: break
            lt = np.arange(i1 - i0) / SR
            ch = chords[(b // 4) % 4]
            env = (1.0 - np.exp(-lt * 32)) * np.exp(-lt * 1.9)
            sig = sum(np.sin(2 * np.pi * f * lt) for f in ch) / 4.0 * env * 0.55
            bass = 0.35 * np.sin(2 * np.pi * (ch[0] * 0.5) * lt) * env
            l[i0:i1] += sig * 0.9 + bass
            r[i0:i1] += sig * 1.0 + bass
            # Soft shaker tick
            if i0 + int(0.06 * SR) < n:
                sl = np.arange(int(0.06 * SR)) / SR
                sh = np.random.normal(0, 1, len(sl)) * np.exp(-sl * 65) * 0.08
                l[i0:i0 + len(sl)] += sh
                r[i0:i0 + len(sl)] += sh * 0.85
        cutoff = 1950.0
    else:
        # Uplifting D-major orchestral-piano crescendo (120 BPM)
        step_s = 0.25
        chords = [
            [293.66, 369.99, 440.00, 587.33],
            [246.94, 293.66, 369.99, 493.88],
            [196.00, 246.94, 293.66, 392.00],
            [220.00, 277.18, 329.63, 440.00],
        ]
        for s in range(int(math.ceil(dur_s / step_s))):
            t0 = s * step_s
            prog = min(1.0, t0 / max(1.0, dur_s * 0.78))
            i0 = int(t0 * SR); i1 = min(n, int((t0 + 0.72) * SR))
            if i0 >= n: break
            lt = np.arange(i1 - i0) / SR
            ch = chords[(s // 8) % 4]
            f = ch[s % 4] * (2.0 if prog > 0.6 and s % 4 == 3 else 1.0)
            env = (1.0 - np.exp(-lt * 60)) * np.exp(-lt * 4.5)
            note = (0.72 * np.sin(2 * np.pi * f * lt) + 0.20 * np.sin(2 * np.pi * f * 2 * lt)) * env * (0.22 + 0.34 * prog)
            l[i0:i1] += note * (0.78 if s % 2 == 0 else 1.0)
            r[i0:i1] += note * (1.0 if s % 2 == 0 else 0.78)
            if s % 8 == 0:
                benv = (1.0 - np.exp(-lt * 20)) * np.exp(-lt * 1.4)
                bass = 0.40 * np.sin(2 * np.pi * (ch[0] * 0.25) * lt) * benv * (0.6 + 0.4 * prog)
                l[i0:i1] += bass; r[i0:i1] += bass
        cutoff = 2800.0

    sos = butter(2, cutoff, btype="low", fs=SR, output="sos")
    l = sosfilt(sos, l); r = sosfilt(sos, r)
    pk = max(1e-6, float(max(np.max(np.abs(l)), np.max(np.abs(r)))))
    return (l / pk * 0.28).astype(np.float32), (r / pk * 0.28).astype(np.float32)


def add_sfx(l, r, kind: str, at_s: float):
    i0 = int(at_s * SR)
    if kind == "boom":
        dur = 1.0; i1 = min(len(l), i0 + int(dur * SR))
        if i1 <= i0: return
        lt = np.arange(i1 - i0) / SR
        f = 122.0 * np.exp(-lt * 6.5) + 34.0
        sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-lt * 3.1) * 0.48
        l[i0:i1] += sig.astype(np.float32); r[i0:i1] += sig.astype(np.float32)
    elif kind == "whoosh":
        dur = 0.34; i1 = min(len(l), i0 + int(dur * SR))
        if i1 <= i0: return
        lt = np.arange(i1 - i0) / SR
        sos = butter(2, [300.0, 2000.0], btype="band", fs=SR, output="sos")
        sig = sosfilt(sos, np.random.normal(0, 1, len(lt))) * np.sin(np.pi * np.clip(lt / dur, 0, 1)) * 0.26
        l[i0:i1] += sig.astype(np.float32); r[i0:i1] += (sig * 0.9).astype(np.float32)
    elif kind == "chime":
        for fi, f in enumerate([587.33, 880.00, 1174.66]):
            j0 = int((at_s + fi * 0.08) * SR); j1 = min(len(l), j0 + int(0.95 * SR))
            if j1 <= j0: continue
            lt = np.arange(j1 - j0) / SR
            sig = np.sin(2 * np.pi * f * lt) * np.exp(-lt * 3.6) * 0.18
            l[j0:j1] += sig.astype(np.float32); r[j0:j1] += sig.astype(np.float32)


async def build_audio(short_id: str) -> dict:
    sdir = BASE / short_id
    adir = sdir / "audio"; adir.mkdir(exist_ok=True)
    odir = sdir / "out"; odir.mkdir(exist_ok=True)
    script = json.loads((sdir / "script.json").read_text())

    cursor = 0.22
    segments, tracks, sfx_list = [], [], []
    sub_t = None

    print(f"\n[{short_id}] Synthesizing audio...")
    for idx, line in enumerate(script):
        mp3, words = await synth_line(adir, line, idx)
        pcm = decode_mono(mp3)
        nz = np.where(np.abs(pcm) > 0.004)[0]
        ts = max(0, int(nz[0]) - int(0.03 * SR)) if len(nz) else 0
        te = min(len(pcm), int(nz[-1]) + int(0.06 * SR)) if len(nz) else len(pcm)
        sh = ts / SR
        pcm = pcm[ts:te]
        pk = float(np.max(np.abs(pcm))) if len(pcm) else 1.0
        if pk > 1e-4: pcm *= 0.90 / pk
        st = cursor; en = st + len(pcm) / SR
        sw = []
        for w in words:
            ws = max(st, st + w["offset"] - sh)
            we = min(en, ws + max(0.05, w["duration"]))
            sw.append({"word": w["word"], "start": round(ws, 3), "end": round(we, 3)})
            if line.get("cta") and sub_t is None and w["word"].strip().lower().strip(".,!?—-") == "subscribe":
                sub_t = round(ws, 3)
        seg = {**line, "name": HOSTS[line["speaker"]]["name"], "color": HOSTS[line["speaker"]]["color"],
               "start": round(st, 3), "end": round(en, 3), "words": sw}
        segments.append(seg); tracks.append((st, pcm))
        if line.get("sfx"): sfx_list.append((line["sfx"], max(0.0, st - 0.03)))
        print(f"  [{st:5.2f}s - {en:5.2f}s] {seg['name']:6s} | {line['card']:12s} | {line['text'][:46]}...")
        cursor = en + float(line.get("pause_after", 0.18))

    dur = round(cursor + 0.35, 3)
    nsamp = int(math.ceil(dur * SR))
    speech = np.zeros(nsamp, dtype=np.float32)
    for st, pcm in tracks:
        i0 = int(st * SR); i1 = min(nsamp, i0 + len(pcm))
        speech[i0:i1] += pcm[:i1 - i0]

    bl, br = synth_unique_score(short_id, dur)
    win = int(0.05 * SR)
    sc = np.convolve(np.abs(speech), np.ones(win) / win, mode="same")
    duck = np.clip(1.0 - sc * 4.8, 0.34, 1.0)
    fi = np.clip(np.arange(nsamp) / (0.25 * SR), 0, 1)
    fo = np.clip((nsamp - np.arange(nsamp)) / (0.9 * SR), 0, 1)
    ml = speech + bl * duck * fi * fo
    mr = speech + br * duck * fi * fo

    for kind, at in sfx_list: add_sfx(ml, mr, kind, at)
    if sub_t: add_sfx(ml, mr, "chime", sub_t)

    raw_w = adir / "master_raw.wav"; master_w = adir / "master.wav"
    write_wav(raw_w, ml, mr)
    subprocess.run(["ffmpeg", "-y", "-i", str(raw_w), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-ar", str(SR), "-ac", "2", str(master_w), "-loglevel", "error"], check=True)

    # SRT captions
    def fmt(s: float) -> str:
        ms = int(round(s * 1000))
        h = ms // 3_600_000; ms %= 3_600_000
        m = ms // 60_000; ms %= 60_000
        sec = ms // 1000; ms %= 1000
        return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"

    srt, cidx = [], 1
    for seg in segments:
        ws = seg["words"]
        for i in range(0, len(ws), 5):
            ch = ws[i:i + 5]
            if ch:
                srt.append(f"{cidx}\n{fmt(ch[0]['start'])} --> {fmt(ch[-1]['end'])}\n{' '.join(w['word'] for w in ch)}\n")
                cidx += 1
    (odir / f"captions_{short_id}.srt").write_text("\n".join(srt))

    tl = {"short_id": short_id, "fps": FPS, "duration": dur, "total_frames": int(math.ceil(dur * FPS)),
          "subscribe_time": sub_t, "segments": segments}
    (sdir / "timeline.json").write_text(json.dumps(tl, indent=2))
    print(f"  -> {dur:.2f}s ({tl['total_frames']} frames)")
    return tl


def ken_burns(img: Image.Image, prog: float, kb: list[float]) -> Image.Image:
    z0, z1, px, py = kb
    z = z0 + (z1 - z0) * (0.5 - 0.5 * math.cos(math.pi * min(1, max(0, prog))))
    cw, ch = W / z, H / z
    cx = W / 2 + px * W * (prog - 0.5)
    cy = H / 2 + py * H * (prog - 0.5)
    x0 = max(0, min(W - cw, cx - cw / 2))
    y0 = max(0, min(H - ch, cy - ch / 2))
    return img.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.Resampling.BILINEAR)


def draw_centered_text(draw, text, y, sz, fill, stroke=None, sw=0):
    f = get_font(sz)
    bb = draw.textbbox((0, 0), text, font=f)
    tw = bb[2] - bb[0]
    draw.text(((W - tw) / 2, y), text, font=f, fill=fill, anchor="lt",
              stroke_fill=stroke, stroke_width=sw)


def draw_card(draw: ImageDraw.ImageDraw, short_id: str, card: str, prog: float):
    ease = 1 - (1 - min(1.0, max(0.0, prog * 1.9))) ** 3
    if short_id == "short05":
        accent, bg = (251, 113, 133, 255), (24, 8, 14, 212)
        if card == "hook":
            draw.rounded_rectangle([76, 218, W - 76, 442], 28, fill=bg, outline=accent, width=4)
            draw_centered_text(draw, "TRADING MATH TRAP", 252, 34, (253, 230, 138))
            draw_centered_text(draw, "-50%  +50%", 306, 76, (255, 255, 255))
            draw_centered_text(draw, "≠  BREAK EVEN!", 386, 42, (251, 113, 133))
        elif card == "myth_check":
            draw.rounded_rectangle([76, 218, W - 76, 486], 28, fill=(14, 16, 26, 215), outline=(251, 191, 36), width=4)
            draw_centered_text(draw, "$10,000 REALITY CHECK", 248, 32, (253, 230, 138))
            draw_centered_text(draw, "Lose 50%  →  $5,000", 306, 48, (251, 113, 133))
            draw_centered_text(draw, "Gain 50%  →  $7,500", 368, 48, (248, 250, 252))
            draw_centered_text(draw, "STILL DOWN -25% (-$2,500)", 430, 34, (251, 191, 36))
        elif card == "asymmetry":
            draw.rounded_rectangle([68, 214, W - 68, 560], 28, fill=(14, 12, 22, 222), outline=accent, width=4)
            draw_centered_text(draw, "BREAK-EVEN CLIMB NEEDED", 242, 32, (253, 230, 138))
            rows = [("-10%", "+11.1%", 0.14), ("-20%", "+25.0%", 0.25), ("-50%", "+100%", 0.50), ("-90%", "+900%", 0.96)]
            for idx, (ls, gn, bw) in enumerate(rows):
                ry = 302 + idx * 62
                draw.text((104, ry), ls, font=get_font(34), fill=(251, 113, 133))
                bar_max = 520
                wcur = int(bar_max * bw * ease)
                draw.rounded_rectangle([240, ry + 4, 240 + bar_max, ry + 38], 10, fill=(40, 44, 58))
                col = (52, 211, 153) if idx < 2 else (244, 63, 94)
                if wcur > 12:
                    draw.rounded_rectangle([240, ry + 4, 240 + wcur, ry + 38], 10, fill=col)
                draw.text((785, ry), gn, font=get_font(34), fill=(248, 250, 252))
        else:
            draw.rounded_rectangle([84, 222, W - 84, 424], 28, fill=(10, 22, 28, 214), outline=(52, 211, 153), width=4)
            draw_centered_text(draw, "PRO TRADER RULE", 254, 34, (52, 211, 153))
            draw_centered_text(draw, "PROTECT THE DOWNSIDE", 316, 48, (253, 230, 138))
            draw_centered_text(draw, "FIRST", 368, 44, (255, 255, 255))

    elif short_id == "short06":
        if card == "hook":
            draw.rounded_rectangle([82, 216, W - 82, 434], 28, fill=(10, 14, 24, 215), outline=(251, 191, 36), width=4)
            draw_centered_text(draw, "MONEY FLOW X-RAY", 250, 34, (110, 231, 183))
            draw_centered_text(draw, "SAME $1,000", 304, 78, (253, 230, 138))
            draw_centered_text(draw, "3 DIFFERENT OUTCOMES", 386, 36, (248, 250, 252))
        elif card == "poor_mid":
            draw.rounded_rectangle([68, 214, W - 68, 508], 28, fill=(12, 16, 26, 218), outline=(96, 165, 250), width=4)
            draw_centered_text(draw, "PATTERNS 1 & 2 (20 YRS @ 8%)", 244, 30, (147, 197, 253))
            draw.text((104, 302), "POOR:  $800 Spend · $200 Debt", font=get_font(32), fill=(251, 113, 133))
            draw.text((104, 348), "  →  $0 Invested  =  $0", font=get_font(34), fill=(248, 250, 252))
            draw.text((104, 404), "MIDDLE:  $650 Bills · $250 Loans", font=get_font(32), fill=(96, 165, 250))
            draw.text((104, 448), "  →  $100/mo  =  $58,902", font=get_font(34), fill=(253, 230, 138))
        elif card == "wealthy_pipe":
            draw.rounded_rectangle([68, 214, W - 68, 520], 28, fill=(6, 32, 26, 224), outline=(52, 211, 153), width=5)
            draw_centered_text(draw, "PATTERN 3: WEALTHY LOOP", 244, 34, (110, 231, 183))
            draw_centered_text(draw, "$400 INVESTED FIRST", 296, 48, (253, 230, 138))
            draw_centered_text(draw, "$450 Life  ·  $150 Guilt-Free Fun", 354, 32, (226, 232, 240))
            draw_centered_text(draw, "20 YR:  $235,608", 412, 46, (52, 211, 153))
            draw_centered_text(draw, "30 YR:  $596,144", 464, 50, (253, 230, 138))
        else:
            draw.rounded_rectangle([76, 174, W - 76, 374], 28, fill=(10, 20, 24, 218), outline=(251, 191, 36), width=5)
            draw_centered_text(draw, "30-YR GAP (SAME $1,000)", 202, 30, (110, 231, 183))
            draw_centered_text(draw, "+$447,108", 248, 72, (253, 230, 138))
            draw_centered_text(draw, "FLIP YOUR PIPES FIRST", 328, 34, (255, 255, 255))

    else:  # short07
        if card == "hook":
            draw.rounded_rectangle([72, 214, W - 72, 444], 28, fill=(24, 18, 10, 216), outline=(251, 191, 36), width=4)
            draw_centered_text(draw, "EXPONENTIAL CHALLENGE", 246, 32, (110, 231, 183))
            draw_centered_text(draw, "$1,000,000 CASH", 302, 54, (255, 255, 255))
            draw_centered_text(draw, "VS  1¢ DOUBLED (30 DAYS)", 372, 42, (253, 230, 138))
        elif card == "slow_start":
            draw.rounded_rectangle([76, 218, W - 76, 480], 28, fill=(18, 18, 22, 218), outline=(251, 191, 36), width=4)
            draw_centered_text(draw, "THE BORING BEGINNING", 250, 32, (253, 230, 138))
            draw_centered_text(draw, "DAY 1:   $0.01", 308, 46, (226, 232, 240))
            draw_centered_text(draw, "DAY 10:  $5.12", 364, 46, (226, 232, 240))
            draw_centered_text(draw, "DAY 20:  $5,243", 420, 48, (52, 211, 153))
        elif card == "explosion":
            day = 25 + min(5, int(prog * 5.99))
            val = 0.01 * (2 ** (day - 1))
            draw.rounded_rectangle([68, 214, W - 68, 496], 28, fill=(38, 24, 6, 228), outline=(253, 230, 138), width=5)
            draw_centered_text(draw, f"DAY {day} OF 30", 248, 38, (110, 231, 183))
            draw_centered_text(draw, f"${val:,.2f}", 314, 70, (253, 230, 138))
            draw_centered_text(draw, "DAY 27: $671K  ·  DAY 28: $1.34M", 408, 32, (248, 250, 252))
            draw_centered_text(draw, "DAY 30:  $5,368,709.12", 448, 36, (52, 211, 153))
        else:
            draw.rounded_rectangle([76, 220, W - 76, 434], 28, fill=(24, 18, 10, 216), outline=(251, 191, 36), width=5)
            draw_centered_text(draw, "BEATS $1M CASH BY", 252, 32, (110, 231, 183))
            draw_centered_text(draw, "+$4,368,709", 308, 72, (253, 230, 138))
            draw_centered_text(draw, "WEALTH GROWS IN CURVES", 388, 36, (255, 255, 255))


def draw_atmosphere(draw: ImageDraw.ImageDraw, short_id: str, t: float):
    if short_id == "short05":
        # Falling rain streaks
        for i in range(42):
            x = (i * 97 + int(t * 90)) % W
            y = (i * 173 + int(t * (900 + (i % 5) * 140))) % H
            draw.line([(x, y), (x - 8, y + 48)], fill=(180, 210, 255, 62), width=2)
    elif short_id == "short06":
        # Rising glowing liquid currency bubbles
        for i in range(28):
            x = (i * 131 + int(math.sin(t * 1.4 + i) * 28)) % W
            y = H - ((i * 149 + int(t * (120 + (i % 4) * 35))) % H)
            r = 5 + (i % 4) * 3
            col = (251, 113, 133, 85) if x < W * 0.34 else (96, 165, 250, 85) if x < W * 0.67 else (253, 230, 138, 105)
            draw.ellipse([x - r, y - r, x + r, y + r], fill=col)
    else:
        # Shimmering golden dust motes
        for i in range(40):
            x = (i * 113 + int(math.sin(t * 1.2 + i) * 32)) % W
            y = H - ((i * 127 + int(t * (75 + (i % 5) * 24))) % H)
            r = 3 + (i % 3) * 2
            a = int(70 + 60 * abs(math.sin(t * 2.5 + i)))
            draw.ellipse([x - r, y - r, x + r, y + r], fill=(253, 230, 138, a))


def render_frame(short_id: str, tl: dict, plates: dict, fidx: int) -> Image.Image:
    t = fidx / FPS
    segs = tl["segments"]
    seg = next((s for s in segs if s["start"] <= t <= s["end"] + 0.18), None)
    if seg is None:
        seg = segs[0] if t < segs[0]["start"] else segs[-1]
    dur = max(0.25, seg["end"] - seg["start"])
    prog = min(1.0, max(0.0, (t - seg["start"]) / dur))

    # Base photorealistic plate with smooth Ken Burns cinema motion
    frame = ken_burns(plates[seg["plate"]], prog, seg["kb"]).convert("RGBA")

    # Quick smooth cross-dissolve from previous plate (0.35s)
    sidx = segs.index(seg)
    if sidx > 0 and t - seg["start"] < 0.35:
        prev_seg = segs[sidx - 1]
        if prev_seg["plate"] != seg["plate"]:
            alpha = max(0.0, min(1.0, (t - seg["start"]) / 0.35))
            prev_img = ken_burns(plates[prev_seg["plate"]], 1.0, prev_seg["kb"]).convert("RGBA")
            frame = Image.blend(prev_img, frame, alpha)

    # Subtle top & bottom gradient scrims for razor-sharp mobile legibility
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for y in range(0, 260, 4):
        od.rectangle([0, y, W, y + 4], fill=(4, 6, 12, int(150 * (1 - y / 260))))
    for y in range(H - 520, H, 4):
        od.rectangle([0, y, W, y + 4], fill=(4, 6, 12, int(195 * ((y - (H - 520)) / 520))))

    draw_atmosphere(od, short_id, t)

    # Top pill badge
    num_str = short_id[-2:]
    od.rounded_rectangle([W // 2 - 250, 96, W // 2 + 250, 156], 30, fill=(8, 12, 22, 215), outline=(251, 191, 36, 210), width=3)
    draw_centered_text(od, f"THE WEALTH DESK  ·  SHORT {num_str}", 111, 26, (253, 230, 138))

    # Beat HUD card
    draw_card(od, short_id, seg["card"], prog)

    # Auto-fitted kinetic mobile-safe captions
    words = seg.get("words", [])
    cur = -1
    for i, w in enumerate(words):
        if t >= w["start"] - 0.04:
            cur = i
    if cur >= 0:
        chunk = words[(cur // 3) * 3: (cur // 3) * 3 + 3]
        accent = (251, 113, 133) if short_id == "short05" else (52, 211, 153) if short_id == "short06" else (253, 230, 138)
        fsz = 64
        gap = 22
        max_w = W - 130
        while fsz >= 36:
            f = get_font(fsz)
            widths = [od.textbbox((0, 0), w["word"].upper(), font=f)[2] for w in chunk]
            tot = sum(widths) + gap * (len(chunk) - 1)
            if tot <= max_w - 52:
                break
            fsz -= 4
        f = get_font(fsz)
        box_w = min(max_w, tot + 64)
        yc = 1470
        od.rounded_rectangle([W // 2 - box_w // 2, yc - 54, W // 2 + box_w // 2, yc + 54], 26, fill=(6, 9, 16, 208))
        cx = W // 2 - tot / 2
        for ci, w in enumerate(chunk):
            is_act = ((cur // 3) * 3 + ci) == cur
            txt = w["word"].upper()
            od.text((cx, yc), txt, font=f, fill=accent if is_act else (248, 250, 252),
                    anchor="lm", stroke_fill=(4, 6, 10), stroke_width=max(4, fsz // 12))
            cx += widths[ci] + gap

    # Subscribe pill on final beat
    sub_t = tl.get("subscribe_time")
    if sub_t and t >= sub_t - 0.08:
        sub_txt = "SUBSCRIBE FOR WEEKLY MATH"
        sf = get_font(26)
        sbb = od.textbbox((0, 0), sub_txt, font=sf)
        stw = sbb[2] - sbb[0]
        pill_hw = max(290, stw // 2 + 48)
        od.rounded_rectangle([W // 2 - pill_hw, 1575, W // 2 + pill_hw, 1650], 37, fill=(220, 38, 38, 240), outline=(254, 202, 202), width=3)
        draw_centered_text(od, sub_txt, 1599, 26, (255, 255, 255))

    # Footer micro disclaimer
    draw_centered_text(od, "Illustrative math · Educational only, not financial advice", 1742, 22, (203, 213, 225, 165))

    # Beat impact flash
    fl = seg.get("flash")
    if fl and t - seg["start"] < 0.22:
        a = int((1 - (t - seg["start"]) / 0.22) * 105)
        fc = (244, 63, 94, a) if fl == "crimson" else (52, 211, 153, a) if fl == "emerald" else (253, 230, 138, a)
        od.rectangle([0, 0, W, H], fill=fc)

    return Image.alpha_composite(frame, ov).convert("RGB")


def load_plates(short_id: str) -> dict[str, Image.Image]:
    adir = BASE / short_id / "assets"
    out = {}
    for p in adir.glob("plate*.jpg"):
        im = Image.open(p).convert("RGB")
        # Fit/cover 1080x1920 cleanly
        scale = max(W / im.width, H / im.height)
        nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)
        x0 = (nw - W) // 2; y0 = (nh - H) // 2
        out[p.name] = im.crop((x0, y0, x0 + W, y0 + H))
    return out


def encode_short(short_id: str, tl: dict, plates: dict):
    sdir = BASE / short_id
    odir = sdir / "out"
    master = odir / f"wealth_desk_{short_id}_master.mp4"
    email_mp4 = odir / f"wealth_desk_{short_id}_email.mp4"
    audio_w = sdir / "audio" / "master.wav"
    total = tl["total_frames"]

    print(f"[{short_id}] Encoding {total} frames -> {master.name} ...")
    proc = subprocess.Popen([
        "ffmpeg", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-i", str(audio_w),
        "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest",
        str(master),
    ], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    for fidx in range(total):
        fr = render_frame(short_id, tl, plates, fidx)
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    proc.wait()
    assert proc.returncode == 0, f"FFmpeg failed on {short_id}"

    # Create compact <10 MB email copy (720x1280)
    subprocess.run([
        "ffmpeg", "-y", "-i", str(master), "-vf", "scale=720:1280",
        "-c:v", "libx264", "-preset", "fast", "-crf", "26",
        "-maxrate", "1200k", "-bufsize", "2400k",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", str(email_mp4), "-loglevel", "error"
    ], check=True)
    msz = master.stat().st_size / 1e6
    esz = email_mp4.stat().st_size / 1e6
    print(f"  DONE {short_id}: master={msz:.2f} MB | email={esz:.2f} MB")


async def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--preview"
    for sid in ("short05", "short06", "short07"):
        tl_path = BASE / sid / "timeline.json"
        if not tl_path.exists() or mode == "--preview":
            tl = await build_audio(sid)
        else:
            tl = json.loads(tl_path.read_text())
        plates = load_plates(sid)
        if mode == "--preview":
            for si, seg in enumerate(tl["segments"]):
                mid_f = min(tl["total_frames"] - 1, int(((seg["start"] + seg["end"]) * 0.52) * FPS))
                img = render_frame(sid, tl, plates, mid_f)
                out_p = BASE / sid / "out" / f"preview_{si+1:02d}_{seg['card']}.png"
                img.save(out_p)
            print(f"  Saved 4 QA previews -> {BASE / sid / 'out'}")
        elif mode == "--render":
            encode_short(sid, tl, plates)


if __name__ == "__main__":
    asyncio.run(main())
