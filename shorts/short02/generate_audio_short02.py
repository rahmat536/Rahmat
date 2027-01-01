#!/usr/bin/env python3
"""Generate 4-host neural TTS, bespoke C-minor -> Eb-major neo-soul Rhodes score,
rain ambience, synced foley SFX, sidechain ducking, -14 LUFS loudnorm,
captions_short02.srt, and frame-accurate timeline.json.
"""
import asyncio
import json
import math
import subprocess
from pathlib import Path

import edge_tts
import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).parent
AUDIO_DIR = ROOT / "audio"
OUT_DIR = ROOT / "out"
AUDIO_DIR.mkdir(exist_ok=True)
OUT_DIR.mkdir(exist_ok=True)

SR = 48000
FPS = 24


def load_wav_mono(path: Path) -> np.ndarray:
    data, sr = sf.read(str(path), dtype="float32")
    if data.ndim > 1:
        data = data.mean(axis=1)
    if sr != SR:
        num = int(round(len(data) * SR / sr))
        data = signal.resample(data, num).astype(np.float32)
    return data


def mp3_to_wav(mp3_path: Path, wav_path: Path) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(mp3_path),
            "-ar", str(SR), "-ac", "1",
            "-af", "silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.04,areverse,silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.06,areverse",
            str(wav_path),
        ],
        check=True,
    )


async def synth_all(script: dict) -> list[dict]:
    entries = []
    for line in script["lines"]:
        host = script["hosts"][line["speaker"]]
        mp3_path = AUDIO_DIR / f"{line['id']}.mp3"
        wav_path = AUDIO_DIR / f"{line['id']}.wav"
        comm = edge_tts.Communicate(
            text=line["text"],
            voice=host["voice"],
            rate=host.get("rate", "+5%"),
            pitch=host.get("pitch", "+0Hz"),
        )
        await comm.save(str(mp3_path))
        mp3_to_wav(mp3_path, wav_path)
        samples = load_wav_mono(wav_path)
        # Normalize each speaker peak cleanly so all 4 voices feel matched
        peak = float(np.max(np.abs(samples))) or 1.0
        samples = samples / peak * 0.78
        entries.append({
            **line,
            "wav_path": str(wav_path),
            "samples": samples,
            "duration": len(samples) / SR,
        })
        print(f"TTS {line['id']} ({host['name']}): {len(samples)/SR:.2f}s")
    return entries


def midi_to_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def rhodes_chord(midis: list[float], dur: float, brightness: float = 0.7) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    out = np.zeros_like(t)
    for idx, m in enumerate(midis):
        f = midi_to_hz(m)
        # Slight strum & bell tine overtone for authentic warm electric piano
        delay = idx * 0.018
        tt = np.maximum(0.0, t - delay)
        active = (t >= delay).astype(np.float32)
        env = np.exp(-tt * (1.25 + 0.15 * idx)) * (1.0 - np.exp(-tt * 75.0))
        tine = np.sin(2 * np.pi * f * 2.0 * tt) * np.exp(-tt * 5.8) * 0.24 * brightness
        tine3 = np.sin(2 * np.pi * f * 3.0 * tt) * np.exp(-tt * 9.0) * 0.08 * brightness
        trem = 0.88 + 0.12 * np.sin(2 * np.pi * 3.8 * tt)
        fund = np.sin(2 * np.pi * f * tt) + 0.16 * np.sin(2 * np.pi * f * tt * 1.002)
        out += active * env * trem * (fund * 0.65 + tine + tine3)
    out /= max(1, len(midis)) * 0.85
    # Gentle fade out to prevent clicks
    fade = min(len(out) // 6, int(SR * 0.08))
    if fade > 0:
        out[-fade:] *= np.linspace(1.0, 0.0, fade)
    return out.astype(np.float32)


def add_stereo(buf: np.ndarray, mono: np.ndarray, start_s: float, gain: float = 1.0, pan: float = 0.0) -> None:
    i0 = int(start_s * SR)
    if i0 >= len(buf):
        return
    i1 = min(len(buf), i0 + len(mono))
    seg = mono[: i1 - i0] * gain
    lg = math.cos((pan + 1.0) * math.pi / 4.0)
    rg = math.sin((pan + 1.0) * math.pi / 4.0)
    buf[i0:i1, 0] += seg * lg
    buf[i0:i1, 1] += seg * rg


def make_music_bed(total_dur: float, split_t: float, payoff_t: float) -> np.ndarray:
    """Sleek C-minor lo-fi neo-soul -> Eb-major sunlit uplift @ 96 BPM."""
    n = int(math.ceil(total_dur * SR))
    bed = np.zeros((n, 2), dtype=np.float32)
    rng = np.random.default_rng(4202)
    beat = 60.0 / 96.0  # 0.625s
    bar = beat * 4.0    # 2.5s

    # Chord progressions: moody C minor before split, lifting to radiant Eb major after
    prog_minor = [
        [48, 55, 58, 63, 67],  # Cm9
        [44, 51, 55, 60, 63],  # Abmaj7
        [41, 48, 51, 56, 60],  # Fm9
        [43, 50, 53, 59, 62],  # G7alt-ish
    ]
    prog_major = [
        [51, 58, 62, 67, 70],  # Ebmaj9
        [48, 55, 58, 63, 67],  # Cm9
        [44, 51, 55, 60, 67],  # Abmaj9
        [46, 53, 56, 62, 65],  # Bb9sus
    ]

    t = 0.0
    bi = 0
    while t < total_dur:
        is_bright = t >= split_t - 0.3
        chord = (prog_major if is_bright else prog_minor)[bi % 4]
        bright = 1.0 if t >= payoff_t - 0.2 else (0.78 if is_bright else 0.52)
        c = rhodes_chord(chord, bar * 1.05, brightness=bright)
        add_stereo(bed, c, t, gain=0.22 if is_bright else 0.19, pan=-0.08 if bi % 2 == 0 else 0.08)

        # Warm sub-bass pulse on beats 1 and 3
        bass_midi = chord[0] - 12
        for b_off, g_b in ((0.0, 0.22), (beat * 2.5, 0.12)):
            if t + b_off >= total_dur:
                continue
            bt = np.linspace(0, beat * 1.7, int(SR * beat * 1.7), endpoint=False)
            fb = midi_to_hz(bass_midi)
            bwave = np.sin(2 * np.pi * fb * bt) * np.exp(-bt * 2.4) * (1.0 - np.exp(-bt * 90.0))
            add_stereo(bed, bwave.astype(np.float32), t + b_off, gain=g_b, pan=0.0)

        # Soft brushed kick + crisp hi-hat pocket (tighter after split)
        for step in range(8):
            st = t + step * (beat * 0.5)
            if st >= total_dur:
                break
            if step in (0, 5 if is_bright else 4):
                kt = np.linspace(0, 0.18, int(SR * 0.18), endpoint=False)
                kf = 110.0 * np.exp(-kt * 22.0) + 42.0
                kick = np.sin(2 * np.pi * np.cumsum(kf) / SR) * np.exp(-kt * 16.0)
                add_stereo(bed, kick.astype(np.float32), st, gain=0.14 if is_bright else 0.10, pan=0.0)
            if step in (2, 6):
                # Brushed rim/snare
                sn = rng.standard_normal(int(SR * 0.09)).astype(np.float32)
                sos = signal.butter(3, [1400, 5200], btype="bandpass", fs=SR, output="sos")
                sn = signal.sosfilt(sos, sn) * np.exp(-np.linspace(0, 1, len(sn)) * 22.0)
                add_stereo(bed, sn, st, gain=0.06, pan=0.12)
            # Soft hats
            hh = rng.standard_normal(int(SR * 0.035)).astype(np.float32)
            sos_h = signal.butter(2, 6500, btype="highpass", fs=SR, output="sos")
            hh = signal.sosfilt(sos_h, hh) * np.exp(-np.linspace(0, 1, len(hh)) * 34.0)
            add_stereo(bed, hh, st, gain=0.024 if (step % 2 == 0) else 0.015, pan=-0.18 if step % 2 == 0 else 0.18)

        # Airy glass-harp shimmer arpeggio during payoff
        if t >= payoff_t - 0.5:
            for ai, m in enumerate(chord[2:]):
                at = t + ai * beat * 0.5 + 0.15
                if at >= total_dur:
                    break
                tt = np.linspace(0, 0.9, int(SR * 0.9), endpoint=False)
                fa = midi_to_hz(m + 12)
                arp = np.sin(2 * np.pi * fa * tt) * np.exp(-tt * 3.8) * (1.0 - np.exp(-tt * 140.0))
                add_stereo(bed, arp.astype(np.float32), at, gain=0.055, pan=-0.35 + ai * 0.3)

        t += bar
        bi += 1

    # Soft filtered rain ambience on dark Manhattan section, fading gently at sunrise split
    rain_l = rng.standard_normal(n).astype(np.float32)
    rain_r = rng.standard_normal(n).astype(np.float32)
    sos_r = signal.butter(3, [400, 3800], btype="bandpass", fs=SR, output="sos")
    rain_l = signal.sosfilt(sos_r, rain_l)
    rain_r = signal.sosfilt(sos_r, rain_r)
    times = np.arange(n, dtype=np.float32) / SR
    rain_env = np.clip((split_t + 1.8 - times) / 3.2, 0.08, 1.0) * 0.032
    bed[:, 0] += rain_l * rain_env
    bed[:, 1] += rain_r * rain_env

    # Warm lowpass sweep master tail fade
    tail = int(SR * 1.1)
    if tail < n:
        bed[-tail:, :] *= np.linspace(1.0, 0.0, tail)[:, None]
    return bed


def sfx_ping(freq: float = 1318.5, dur: float = 0.45) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    w = (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 1.5 * t))
    w *= np.exp(-t * 7.5) * (1.0 - np.exp(-t * 250.0))
    return w.astype(np.float32)


def sfx_whoosh(dur: float = 0.55, down: bool = True) -> np.ndarray:
    rng = np.random.default_rng(77 if down else 88)
    n = int(SR * dur)
    noise = rng.standard_normal(n).astype(np.float32)
    out = np.zeros(n, dtype=np.float32)
    chunks = 10
    cs = n // chunks
    for i in range(chunks):
        frac = i / max(1, chunks - 1)
        fc = (1800 * (1 - frac) + 260 * frac) if down else (280 * (1 - frac) + 2400 * frac)
        sos = signal.butter(2, [max(80, fc * 0.55), min(SR * 0.45, fc * 1.75)], btype="bandpass", fs=SR, output="sos")
        seg = noise[i * cs : (i + 1) * cs]
        out[i * cs : (i + 1) * cs] = signal.sosfilt(sos, seg)
    env = np.sin(np.linspace(0, np.pi, n)) ** 1.3
    return (out * env).astype(np.float32)


def sfx_click_lock() -> np.ndarray:
    t = np.linspace(0, 0.14, int(SR * 0.14), endpoint=False)
    c1 = np.sin(2 * np.pi * 880 * t) * np.exp(-t * 48)
    c2 = np.sin(2 * np.pi * 1760 * np.maximum(0, t - 0.03)) * (t >= 0.03) * np.exp(-np.maximum(0, t - 0.03) * 35)
    return ((c1 + c2 * 0.8) * 0.8).astype(np.float32)


def sfx_sub_boom() -> np.ndarray:
    t = np.linspace(0, 1.0, int(SR * 1.0), endpoint=False)
    f = 95.0 * np.exp(-t * 4.5) + 38.0
    w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.8) * (1.0 - np.exp(-t * 160.0))
    return w.astype(np.float32)


def fmt_srt_time(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


async def main() -> None:
    script = json.loads((ROOT / "script.json").read_text())
    entries = await synth_all(script)

    # Assemble voice timeline with clean intro pad
    cur = 0.25
    segments = []
    captions = []
    for e in entries:
        start = cur
        end = start + e["duration"]
        segments.append({
            "id": e["id"],
            "beat": e["beat"],
            "speaker": e["speaker"],
            "text": e["text"],
            "start": round(start, 4),
            "end": round(end, 4),
            "duration": round(e["duration"], 4),
            "caption_chunks": e["caption_chunks"],
            "samples": e["samples"],
        })
        # Distribute caption chunks proportionally by character count
        chunks = e["caption_chunks"]
        total_chars = sum(len(c) for c in chunks) or 1
        ct = start
        for c in chunks:
            cd = e["duration"] * (len(c) / total_chars)
            captions.append({"start": round(ct, 4), "end": round(ct + cd, 4), "text": c, "speaker": e["speaker"]})
            ct += cd
        cur = end + e["pause_after"]

    total_dur = cur
    total_samples = int(math.ceil(total_dur * SR))

    voice_bus = np.zeros((total_samples, 2), dtype=np.float32)
    for seg in segments:
        add_stereo(voice_bus, seg["samples"], seg["start"], gain=0.95, pan=0.0)

    # Compute smooth voice RMS envelope for sidechain ducking + UI audio ring
    hop = int(SR / FPS)
    n_frames = int(math.ceil(total_dur * FPS))
    voice_mono = voice_bus.mean(axis=1)
    rms_frames = []
    for fi in range(n_frames):
        s0 = fi * hop
        s1 = min(len(voice_mono), s0 + hop)
        if s1 > s0:
            r = float(np.sqrt(np.mean(voice_mono[s0:s1] ** 2)))
        else:
            r = 0.0
        rms_frames.append(round(min(1.0, r * 4.2), 4))

    # Locate key cue times
    by_id = {s["id"]: s for s in segments}
    split_t = by_id["l3_rule"]["start"]
    payoff_t = by_id["l4_math"]["start"]
    cta_t = by_id["l5_cta"]["start"]

    music = make_music_bed(total_dur, split_t, payoff_t)

    # Sidechain duck music under voice cleanly
    env_voice = np.abs(voice_mono)
    sos_env = signal.butter(1, 5.0, btype="lowpass", fs=SR, output="sos")
    env_smooth = signal.sosfilt(sos_env, env_voice)
    duck = np.clip(1.0 - env_smooth * 3.8, 0.36, 1.0)
    music *= duck[:, None]

    # Synced foley SFX bus
    sfx = np.zeros((total_samples, 2), dtype=np.float32)
    add_stereo(sfx, sfx_ping(1046.5, 0.38), 0.12, gain=0.18, pan=0.15)  # Paycheck raise alert ping
    add_stereo(sfx, sfx_whoosh(0.55, down=True), by_id["l2_creep"]["start"] + 0.2, gain=0.18, pan=-0.2)
    add_stereo(sfx, sfx_click_lock(), split_t + 0.08, gain=0.22, pan=0.0)  # 50/50 brass lock click
    add_stereo(sfx, sfx_whoosh(0.60, down=False), split_t + 0.05, gain=0.16, pan=0.15)
    add_stereo(sfx, sfx_sub_boom(), payoff_t + 5.8, gain=0.26, pan=0.0)  # $1.44M / +$957K reveal boom
    add_stereo(sfx, sfx_ping(1244.5, 0.55), payoff_t + 5.82, gain=0.18, pan=0.22)
    add_stereo(sfx, sfx_ping(1568.0, 0.65), cta_t + 0.05, gain=0.15, pan=-0.12)

    mix = voice_bus + music + sfx
    peak = float(np.max(np.abs(mix))) or 1.0
    if peak > 0.96:
        mix = mix / peak * 0.94

    raw_wav = AUDIO_DIR / "master_raw.wav"
    master_wav = AUDIO_DIR / "master.wav"
    sf.write(str(raw_wav), mix, SR, subtype="PCM_16")

    # Apply broadcast-standard YouTube loudness normalization (-14 LUFS / -1.0 TP)
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(raw_wav),
            "-af", "loudnorm=I=-14:TP=-1.0:LRA=9",
            "-ar", str(SR), "-ac", "2",
            str(master_wav),
        ],
        check=True,
    )

    # Measure final loudness for QA logs
    probe = subprocess.run(
        [
            "ffmpeg", "-i", str(master_wav),
            "-af", "ebur128=peak=true", "-f", "null", "-",
        ],
        capture_output=True, text=True,
    )
    lufs_lines = [ln.strip() for ln in probe.stderr.splitlines() if "I:" in ln or "Peak:" in ln][-4:]
    print("Loudness:", " | ".join(lufs_lines))

    # Write SRT captions
    srt_lines = []
    for i, c in enumerate(captions, 1):
        srt_lines.append(str(i))
        srt_lines.append(f"{fmt_srt_time(c['start'])} --> {fmt_srt_time(c['end'])}")
        srt_lines.append(c["text"])
        srt_lines.append("")
    srt_path = OUT_DIR / "captions_short02.srt"
    srt_path.write_text("\n".join(srt_lines))

    # Save timeline JSON (strip numpy arrays)
    timeline = {
        "episode": script["episode"],
        "fps": FPS,
        "duration": round(total_dur, 4),
        "total_frames": n_frames,
        "cues": {
            "hook_start": round(by_id["l1_hook"]["start"], 4),
            "creep_start": round(by_id["l2_creep"]["start"], 4),
            "split_start": round(split_t, 4),
            "payoff_start": round(payoff_t, 4),
            "gap_reveal": round(payoff_t + 5.8, 4),
            "cta_start": round(cta_t, 4),
        },
        "hosts": script["hosts"],
        "segments": [{k: v for k, v in s.items() if k != "samples"} for s in segments],
        "captions": captions,
        "rms": rms_frames,
    }
    (ROOT / "timeline.json").write_text(json.dumps(timeline, indent=2) + "\n")
    print(f"DONE audio: {total_dur:.2f}s ({n_frames} frames @ {FPS}fps) -> {master_wav}")


if __name__ == "__main__":
    asyncio.run(main())
