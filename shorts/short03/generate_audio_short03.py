#!/usr/bin/env python3
"""Generate Short 03 high-energy VS-Showdown audio:
- 4 distinct Wealth Desk neural TTS hosts (Maya, Aarav, Elena, Vikram)
- Brand-new D-minor dark cinematic synth-pulse beat (sidechain ducked)
- Custom procedural SFX: sub-bass boom, crimson thunder zap, camera whoosh,
  metallic slab slam, gold shimmer chime
- Exact 24fps RMS amplitude + peak intensity envelope for 3D reactor/lighting pulses
- Word-accurate captions_short03.srt + timeline.json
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
    "aarav":  {"name": "AARAV",  "voice": "en-US-ChristopherNeural",      "color": "#60a5fa", "rate": "+11%", "pitch": "-3Hz"},
    "elena":  {"name": "ELENA",  "voice": "en-US-EmmaMultilingualNeural", "color": "#fb923c", "rate": "+10%", "pitch": "+1Hz"},
    "vikram": {"name": "VIKRAM", "voice": "en-US-BrianMultilingualNeural","color": "#fbbf24", "rate": "+7%",  "pitch": "-5Hz"},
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


def synth_dark_synth_beat(dur_s: float) -> tuple[np.ndarray, np.ndarray]:
    """Brand-new D-minor tense VS-Showdown pulse bed (124 BPM)."""
    n = int(math.ceil(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / SR
    l = np.zeros(n, dtype=np.float64)
    r = np.zeros(n, dtype=np.float64)

    bpm = 124.0
    beat_s = 60.0 / bpm
    step_s = beat_s / 2.0  # 8th-note driving pulse
    # D minor -> Bb -> C -> A7arp progression
    roots = [73.42, 58.27, 65.41, 55.00]
    arp_notes = [
        [146.83, 220.00, 293.66, 349.23],
        [116.54, 174.61, 233.08, 293.66],
        [130.81, 196.00, 261.63, 329.63],
        [110.00, 164.81, 220.00, 277.18],
    ]

    # Driving 8th-note sub-bass pulse
    steps = int(math.ceil(dur_s / step_s))
    for s in range(steps):
        bar = (s // 16) % len(roots)
        t0 = s * step_s
        i0 = int(t0 * SR)
        i1 = min(n, int((t0 + step_s * 0.92) * SR))
        if i0 >= n:
            break
        lt = np.arange(i1 - i0, dtype=np.float64) / SR
        f0 = roots[bar]
        env = (1.0 - np.exp(-lt * 80.0)) * np.exp(-lt * 7.2)
        pulse = (0.72 * np.sin(2 * np.pi * f0 * lt) + 0.25 * np.tanh(2.2 * np.sin(2 * np.pi * f0 * 2 * lt))) * env
        # Kick punch on beats 0, 4, 8, 12
        kick = 0.0
        if s % 4 == 0:
            kf = 115.0 * np.exp(-lt * 24.0) + 42.0
            kph = 2 * np.pi * np.cumsum(kf) / SR
            kick = 0.62 * np.sin(kph) * np.exp(-lt * 13.0)
        l[i0:i1] += pulse * 0.45 + kick * 0.55
        r[i0:i1] += pulse * 0.45 + kick * 0.55

        # Crisp dark arpeggio tick panned subtly L/R
        af = arp_notes[bar][s % 4]
        aenv = (1.0 - np.exp(-lt * 120.0)) * np.exp(-lt * 11.0)
        arp = 0.20 * np.sin(2 * np.pi * af * lt) * aenv + 0.08 * np.sin(2 * np.pi * af * 2.0 * lt) * aenv
        pan = 0.25 + 0.5 * ((s % 2))
        l[i0:i1] += arp * (1.0 - pan * 0.55)
        r[i0:i1] += arp * (0.45 + pan * 0.55)

    # Atmospheric pad swell
    pad = 0.14 * (np.sin(2 * np.pi * 146.83 * t) + np.sin(2 * np.pi * 220.0 * t) * 0.7)
    l += pad
    r += pad

    sos = butter(2, 2200.0, btype="low", fs=SR, output="sos")
    l = sosfilt(sos, l)
    r = sosfilt(sos, r)
    pk = max(1e-6, float(max(np.max(np.abs(l)), np.max(np.abs(r)))))
    return (l / pk * 0.30).astype(np.float32), (r / pk * 0.30).astype(np.float32)


def add_boom(l, r, at_s: float, gain: float = 0.58):
    i0 = int(at_s * SR)
    dur = 1.15
    i1 = min(len(l), i0 + int(dur * SR))
    if i0 >= len(l) or i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float64) / SR
    freq = 128.0 * np.exp(-lt * 6.5) + 34.0
    ph = 2 * np.pi * np.cumsum(freq) / SR
    sig = (np.sin(ph) * np.exp(-lt * 3.1) + 0.18 * np.random.normal(0, 1, len(lt)) * np.exp(-lt * 18.0)) * gain
    l[i0:i1] += sig.astype(np.float32)
    r[i0:i1] += sig.astype(np.float32)


def add_thunder_zap(l, r, at_s: float, gain: float = 0.42):
    i0 = int(at_s * SR)
    dur = 0.72
    i1 = min(len(l), i0 + int(dur * SR))
    if i0 >= len(l) or i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float64) / SR
    noise = np.random.normal(0, 1, len(lt))
    sos = butter(2, [450.0, 4200.0], btype="band", fs=SR, output="sos")
    crackle = sosfilt(sos, noise) * np.exp(-lt * 5.2)
    zap_f = 920.0 * np.exp(-lt * 9.0) + 120.0
    zap = np.sin(2 * np.pi * np.cumsum(zap_f) / SR) * np.exp(-lt * 8.5)
    sig = (crackle * 0.75 + zap * 0.55) * gain
    l[i0:i1] += sig.astype(np.float32)
    r[i0:i1] += (sig * 0.92).astype(np.float32)
    add_boom(l, r, at_s, gain=0.45)


def add_whoosh(l, r, at_s: float, gain: float = 0.28):
    i0 = int(at_s * SR)
    dur = 0.36
    i1 = min(len(l), i0 + int(dur * SR))
    if i0 >= len(l) or i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float64) / SR
    noise = np.random.normal(0, 1, len(lt))
    sos = butter(2, [280.0, 1900.0], btype="band", fs=SR, output="sos")
    env = np.sin(np.pi * np.clip(lt / dur, 0, 1)) ** 1.4
    sig = sosfilt(sos, noise) * env * gain
    pan = np.linspace(0.25, 0.95, len(lt))
    l[i0:i1] += (sig * (1.1 - pan * 0.6)).astype(np.float32)
    r[i0:i1] += (sig * (0.4 + pan * 0.6)).astype(np.float32)


def add_gold_chime(l, r, at_s: float, gain: float = 0.22):
    i0 = int(at_s * SR)
    dur = 1.25
    i1 = min(len(l), i0 + int(dur * SR))
    if i0 >= len(l) or i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float64) / SR
    sig = (
        0.55 * np.sin(2 * np.pi * 587.33 * lt) * np.exp(-lt * 2.8)
        + 0.45 * np.sin(2 * np.pi * 880.00 * lt) * np.exp(-lt * 3.4)
        + 0.30 * np.sin(2 * np.pi * 1174.66 * lt) * np.exp(-lt * 4.5)
    ) * gain
    l[i0:i1] += sig.astype(np.float32)
    r[i0:i1] += sig.astype(np.float32)


def compute_rms(samples: np.ndarray, total_frames: int) -> list[float]:
    hop = SR / FPS
    vals = []
    for f in range(total_frames):
        i0 = int(f * hop)
        i1 = int(min(len(samples), (f + 1) * hop))
        vals.append(float(np.sqrt(np.mean(samples[i0:i1] ** 2))) if i1 > i0 else 0.0)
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
    np.random.seed(2027)
    script = json.loads((ROOT / "script.json").read_text())
    cursor = 0.25
    segments = []
    tracks = []
    sfx_events = []
    sub_time = None

    print("Synthesizing Short 03 VS-Showdown voices...")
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
            cw = w["word"].strip().lower().strip(".,!?—-")
            sw.append({"word": w["word"], "start": round(ws, 3), "end": round(we, 3)})
            if line.get("cta") and sub_time is None and cw == "subscribe":
                sub_time = round(ws, 3)

        seg = {
            "id": line["id"],
            "speaker": line["speaker"],
            "name": HOST_CONFIG[line["speaker"]]["name"],
            "color": HOST_CONFIG[line["speaker"]]["color"],
            "beat": line["beat"],
            "camera": line["camera"],
            "flash": line.get("flash"),
            "impact_burst": bool(line.get("impact_burst", False)),
            "cta": bool(line.get("cta", False)),
            "text": line["text"],
            "start": round(st, 3),
            "end": round(en, 3),
            "words": sw,
        }
        segments.append(seg)
        tracks.append((st, pcm))
        if line.get("sfx"):
            sfx_events.append((line["sfx"], max(0.0, st - 0.05)))
        print(f"  [{seg['start']:5.2f}s - {seg['end']:5.2f}s] {seg['name']:6s} | {line['beat']:16s} | {line['text'][:48]}...")
        cursor = en + float(line.get("pause_after", 0.22))

    total_dur = round(cursor + 0.45, 3)
    total_samples = int(math.ceil(total_dur * SR))
    total_frames = int(math.ceil(total_dur * FPS))

    speech = np.zeros(total_samples, dtype=np.float32)
    for st, pcm in tracks:
        i0 = int(st * SR)
        i1 = min(total_samples, i0 + len(pcm))
        speech[i0:i1] += pcm[:i1 - i0]

    bed_l, bed_r = synth_dark_synth_beat(total_dur)
    win = int(0.05 * SR)
    env_sc = np.convolve(np.abs(speech), np.ones(win) / win, mode="same")
    duck = np.clip(1.0 - env_sc * 4.8, 0.34, 1.0)
    fi = np.clip(np.arange(total_samples) / (0.3 * SR), 0.0, 1.0)
    fo = np.clip((total_samples - np.arange(total_samples)) / (1.0 * SR), 0.0, 1.0)
    mix_l = speech + bed_l * duck * fi * fo
    mix_r = speech + bed_r * duck * fi * fo

    # Trigger SFX
    for kind, at in sfx_events:
        if kind == "boom":
            add_boom(mix_l, mix_r, at, 0.56)
        elif kind == "thunder_zap":
            add_thunder_zap(mix_l, mix_r, at, 0.42)
        elif kind == "whoosh_up":
            add_whoosh(mix_l, mix_r, at, 0.28)
        elif kind == "slam":
            add_boom(mix_l, mix_r, at, 0.52)
            add_whoosh(mix_l, mix_r, at, 0.22)
        elif kind == "boom_chime":
            add_boom(mix_l, mix_r, at, 0.48)
            add_gold_chime(mix_l, mix_r, at + 0.14, 0.24)
    if sub_time is not None:
        add_gold_chime(mix_l, mix_r, sub_time, 0.20)

    raw_wav = AUDIO_DIR / "master_raw.wav"
    master_wav = AUDIO_DIR / "master.wav"
    write_stereo_wav(raw_wav, mix_l, mix_r)
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw_wav),
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
        "-ar", str(SR), "-ac", "2", str(master_wav), "-loglevel", "error"
    ], check=True)

    # SRT captions
    def fmt(s: float) -> str:
        ms = int(round(s * 1000))
        h = ms // 3_600_000; ms %= 3_600_000
        m = ms // 60_000; ms %= 60_000
        sec = ms // 1000; ms %= 1000
        return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"

    srt = []
    idx_c = 1
    for seg in segments:
        ws = seg["words"]
        for i in range(0, len(ws), 5):
            ch = ws[i:i + 5]
            if ch:
                srt.append(f"{idx_c}\n{fmt(ch[0]['start'])} --> {fmt(ch[-1]['end'])}\n{' '.join(w['word'] for w in ch)}\n")
                idx_c += 1
    (ROOT / "out" / "captions_short03.srt").write_text("\n".join(srt))

    timeline = {
        "episode": "Short 03",
        "title": "22% Credit Card vs 8% Index Fund",
        "fps": FPS,
        "duration": total_dur,
        "total_frames": total_frames,
        "events": {"subscribe_time": sub_time, "impact_time": segments[3]["start"] + 0.15},
        "energy": compute_rms(speech + bed_l * 0.4, total_frames),
        "segments": segments,
    }
    (ROOT / "timeline.json").write_text(json.dumps(timeline, indent=2))
    print(f"\nDONE! Short 03 duration: {total_dur:.2f}s ({total_frames} frames @ {FPS}fps)")


if __name__ == "__main__":
    asyncio.run(main())
