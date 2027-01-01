#!/usr/bin/env python3
"""Generate Short 04 audio:
- 4 Wealth Desk neural TTS hosts
- Brand-new uplifting A-major rising piano-pulse & warm shimmer pad (116 BPM)
- Escalating milestone chimes rising cleanly in pitch ($100K -> $250K -> $500K -> $1M)
- Celebratory summit swell + sub boom at $1,000,000
- -14 LUFS loudness normalization, SRT captions, and timeline.json
"""

import asyncio
import json
import math
import subprocess
import wave
from pathlib import Path

import edge_tts
import numpy as np
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).parent
AUDIO_DIR = ROOT / "audio"
AUDIO_DIR.mkdir(exist_ok=True)
SR = 44100
FPS = 24

HOST_CONFIG = {
    "maya":   {"name": "MAYA",   "voice": "en-US-AvaMultilingualNeural",  "color": "#34d399", "rate": "+12%", "pitch": "+1Hz"},
    "aarav":  {"name": "AARAV",  "voice": "en-US-ChristopherNeural",      "color": "#60a5fa", "rate": "+11%", "pitch": "-2Hz"},
    "elena":  {"name": "ELENA",  "voice": "en-US-EmmaMultilingualNeural", "color": "#fb923c", "rate": "+10%", "pitch": "+1Hz"},
    "vikram": {"name": "VIKRAM", "voice": "en-US-BrianMultilingualNeural","color": "#fbbf24", "rate": "+7%",  "pitch": "-4Hz"},
}


def decode_mono(path: Path) -> np.ndarray:
    raw = subprocess.check_output([
        "ffmpeg", "-y", "-i", str(path), "-f", "f32le", "-acodec", "pcm_f32le",
        "-ac", "1", "-ar", str(SR), "-loglevel", "error", "pipe:1"
    ])
    return np.frombuffer(raw, dtype=np.float32).copy()


def write_stereo_wav(path: Path, left: np.ndarray, right: np.ndarray) -> None:
    st = np.clip(np.stack([left, right], axis=1), -0.99, 0.99)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((st * 32767.0).astype(np.int16).tobytes())


async def synth_line(line: dict, idx: int) -> tuple[Path, list[dict]]:
    cfg = HOST_CONFIG[line["speaker"]]
    out_mp3 = AUDIO_DIR / f"{idx:02d}_{line['speaker']}.mp3"
    comm = edge_tts.Communicate(
        line["text"], voice=cfg["voice"], rate=cfg["rate"], pitch=cfg["pitch"],
        boundary="WordBoundary",
    )
    words = []
    with open(out_mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words.append({
                    "word": chunk["text"],
                    "offset": chunk["offset"] / 10_000_000.0,
                    "duration": chunk["duration"] / 10_000_000.0,
                })
    return out_mp3, words


def synth_rising_amajor_score(dur_s: float) -> tuple[np.ndarray, np.ndarray]:
    """Uplifting A-major -> F#m -> Dmaj7 -> E9 rising cinematic piano-pulse bed."""
    n = int(math.ceil(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / SR
    l = np.zeros(n, dtype=np.float64)
    r = np.zeros(n, dtype=np.float64)

    chords = [
        [220.00, 277.18, 329.63, 440.00],  # A major
        [185.00, 220.00, 277.18, 369.99],  # F# minor
        [146.83, 220.00, 277.18, 329.63],  # D maj7
        [164.81, 207.65, 246.94, 329.63],  # E major
    ]
    bar_s = 2.07  # ~116 BPM
    step_s = bar_s / 8.0
    steps = int(math.ceil(dur_s / step_s))

    for s in range(steps):
        bar = (s // 8) % len(chords)
        # Gradual build-up as we ascend toward $1M!
        prog = min(1.0, (s * step_s) / max(1.0, dur_s * 0.72))
        chord = chords[bar]
        t0 = s * step_s
        i0 = int(t0 * SR)
        i1 = min(n, int((t0 + step_s * 2.2) * SR))
        if i0 >= n:
            break
        lt = np.arange(i1 - i0, dtype=np.float64) / SR
        f = chord[s % 4] * (2.0 if (prog > 0.55 and s % 4 == 3) else 1.0)
        env = (1.0 - np.exp(-lt * 65.0)) * np.exp(-lt * 4.2)
        note = (0.72 * np.sin(2 * np.pi * f * lt) + 0.18 * np.sin(2 * np.pi * f * 2 * lt) * np.exp(-lt * 5.0)) * env * (0.28 + 0.24 * prog)
        pan = 0.3 + 0.4 * ((s % 4) / 3.0)
        l[i0:i1] += note * (1.0 - pan * 0.45)
        r[i0:i1] += note * (0.55 + pan * 0.45)

        # Warm root bass on beat 1 of each bar
        if s % 8 == 0:
            bi1 = min(n, int((t0 + bar_s * 1.1) * SR))
            blt = np.arange(bi1 - i0, dtype=np.float64) / SR
            benv = (1.0 - np.exp(-blt * 24.0)) * np.exp(-blt * 0.9)
            bass = 0.42 * np.sin(2 * np.pi * (chord[0] * 0.5) * blt) * benv * (0.65 + 0.35 * prog)
            l[i0:bi1] += bass
            r[i0:bi1] += bass

    # Gentle high-cut shimmer pad
    sos = butter(2, 2600.0, btype="low", fs=SR, output="sos")
    l = sosfilt(sos, l)
    r = sosfilt(sos, r)
    pk = max(1e-6, float(max(np.max(np.abs(l)), np.max(np.abs(r)))))
    return (l / pk * 0.28).astype(np.float32), (r / pk * 0.28).astype(np.float32)


def add_chime(l, r, at_s: float, freqs: list[float], gain: float = 0.24):
    for fi, f in enumerate(freqs):
        i0 = int((at_s + fi * 0.08) * SR)
        dur = 1.05
        i1 = min(len(l), i0 + int(dur * SR))
        if i0 >= len(l) or i1 <= i0:
            continue
        lt = np.arange(i1 - i0, dtype=np.float64) / SR
        sig = (0.72 * np.sin(2 * np.pi * f * lt) * np.exp(-lt * 3.4) + 0.28 * np.sin(2 * np.pi * f * 2 * lt) * np.exp(-lt * 6.5)) * gain
        l[i0:i1] += sig.astype(np.float32) * (0.85 if fi % 2 == 0 else 1.0)
        r[i0:i1] += sig.astype(np.float32) * (1.0 if fi % 2 == 0 else 0.85)


def add_sub_boom(l, r, at_s: float, gain: float = 0.48):
    i0 = int(at_s * SR)
    dur = 1.1
    i1 = min(len(l), i0 + int(dur * SR))
    if i0 >= len(l) or i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float64) / SR
    f = 120.0 * np.exp(-lt * 6.0) + 38.0
    sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-lt * 3.0) * gain
    l[i0:i1] += sig.astype(np.float32)
    r[i0:i1] += sig.astype(np.float32)


def compute_rms(samples: np.ndarray, total_frames: int) -> list[float]:
    hop = SR / FPS
    vals = [float(np.sqrt(np.mean(samples[int(f * hop):int(min(len(samples), (f + 1) * hop))] ** 2))) if int(min(len(samples), (f + 1) * hop)) > int(f * hop) else 0.0 for f in range(total_frames)]
    arr = np.array(vals, dtype=np.float64)
    p95 = max(1e-5, float(np.percentile(arr[arr > 0.004], 95)) if np.any(arr > 0.004) else 1.0)
    norm = np.clip(arr / p95, 0.0, 1.0)
    out = np.zeros_like(norm)
    prev = 0.0
    for i, x in enumerate(norm):
        prev += (0.72 if x > prev else 0.40) * (x - prev)
        out[i] = prev
    return [round(float(v), 3) for v in out]


async def main():
    script = json.loads((ROOT / "script.json").read_text())
    cursor = 0.25
    segments, tracks, sfx = [], [], []
    sub_time = None

    print("Synthesizing Short 04 Golden Ascent voices...")
    for idx, line in enumerate(script):
        mp3, words = await synth_line(line, idx)
        pcm = decode_mono(mp3)
        nz = np.where(np.abs(pcm) > 0.004)[0]
        ts = max(0, int(nz[0]) - int(0.03 * SR)) if len(nz) else 0
        te = min(len(pcm), int(nz[-1]) + int(0.06 * SR)) if len(nz) else len(pcm)
        shift = ts / SR
        pcm = pcm[ts:te]
        pk = float(np.max(np.abs(pcm))) if len(pcm) else 1.0
        if pk > 1e-4:
            pcm = pcm * (0.90 / pk)

        st = cursor
        en = st + len(pcm) / SR
        sw = []
        for w in words:
            ws = max(st, st + w["offset"] - shift)
            we = min(en, ws + max(0.05, w["duration"]))
            sw.append({"word": w["word"], "start": round(ws, 3), "end": round(we, 3)})
            if line.get("cta") and sub_time is None and w["word"].strip().lower().strip(".,!?—-") == "subscribe":
                sub_time = round(ws, 3)

        seg = {
            "id": line["id"], "speaker": line["speaker"],
            "name": HOST_CONFIG[line["speaker"]]["name"],
            "color": HOST_CONFIG[line["speaker"]]["color"],
            "beat": line["beat"], "camera": line["camera"],
            "flash": line.get("flash"), "cta": bool(line.get("cta", False)),
            "text": line["text"], "start": round(st, 3), "end": round(en, 3), "words": sw,
        }
        segments.append(seg)
        tracks.append((st, pcm))
        if line.get("sfx"):
            sfx.append((line["sfx"], max(0.0, st - 0.04)))
        print(f"  [{seg['start']:5.2f}s - {seg['end']:5.2f}s] {seg['name']:6s} | {line['beat']:14s} | {line['text'][:48]}...")
        cursor = en + float(line.get("pause_after", 0.20))

    total_dur = round(cursor + 0.45, 3)
    total_samples = int(math.ceil(total_dur * SR))
    total_frames = int(math.ceil(total_dur * FPS))

    speech = np.zeros(total_samples, dtype=np.float32)
    for st, pcm in tracks:
        i0 = int(st * SR); i1 = min(total_samples, i0 + len(pcm))
        speech[i0:i1] += pcm[:i1 - i0]

    bed_l, bed_r = synth_rising_amajor_score(total_dur)
    win = int(0.05 * SR)
    env_sc = np.convolve(np.abs(speech), np.ones(win) / win, mode="same")
    duck = np.clip(1.0 - env_sc * 4.8, 0.34, 1.0)
    fi = np.clip(np.arange(total_samples) / (0.3 * SR), 0.0, 1.0)
    fo = np.clip((total_samples - np.arange(total_samples)) / (1.0 * SR), 0.0, 1.0)
    mix_l = speech + bed_l * duck * fi * fo
    mix_r = speech + bed_r * duck * fi * fo

    # Escalating milestone chime pitches
    for kind, at in sfx:
        if kind == "chime_low":
            add_chime(mix_l, mix_r, at, [440.0, 554.37], 0.20)
        elif kind == "chime_1":
            add_chime(mix_l, mix_r, at, [554.37, 659.25], 0.20)
        elif kind == "chime_2":
            add_chime(mix_l, mix_r, at, [659.25, 880.00], 0.22)
        elif kind == "summit_boom":
            add_sub_boom(mix_l, mix_r, at, 0.50)
            add_chime(mix_l, mix_r, at + 0.08, [440.0, 554.37, 659.25, 880.0, 1108.73], 0.22)
        elif kind == "chime_3":
            add_chime(mix_l, mix_r, at, [880.0, 1108.73], 0.20)
        elif kind == "summit_chime":
            add_chime(mix_l, mix_r, at, [554.37, 659.25, 880.0, 1318.51], 0.22)
    if sub_time is not None:
        add_chime(mix_l, mix_r, sub_time, [880.0, 1318.51], 0.18)

    raw_wav = AUDIO_DIR / "master_raw.wav"
    master_wav = AUDIO_DIR / "master.wav"
    write_stereo_wav(raw_wav, mix_l, mix_r)
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw_wav),
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
        "-ar", str(SR), "-ac", "2", str(master_wav), "-loglevel", "error"
    ], check=True)

    def fmt(s: float) -> str:
        ms = int(round(s * 1000))
        h = ms // 3_600_000; ms %= 3_600_000
        m = ms // 60_000; ms %= 60_000
        sec = ms // 1000; ms %= 1000
        return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"

    srt, idx_c = [], 1
    for seg in segments:
        ws = seg["words"]
        for i in range(0, len(ws), 5):
            ch = ws[i:i + 5]
            if ch:
                srt.append(f"{idx_c}\n{fmt(ch[0]['start'])} --> {fmt(ch[-1]['end'])}\n{' '.join(w['word'] for w in ch)}\n")
                idx_c += 1
    (ROOT / "out" / "captions_short04.srt").write_text("\n".join(srt))

    tl = {
        "episode": "Short 04",
        "title": "How $500/mo Turns Into $1 Million",
        "fps": FPS, "duration": total_dur, "total_frames": total_frames,
        "events": {"subscribe_time": sub_time},
        "energy": compute_rms(speech + bed_l * 0.35, total_frames),
        "segments": segments,
    }
    (ROOT / "timeline.json").write_text(json.dumps(tl, indent=2))
    print(f"\nDONE! Short 04 duration: {total_dur:.2f}s ({total_frames} frames @ {FPS}fps)")


if __name__ == "__main__":
    asyncio.run(main())
