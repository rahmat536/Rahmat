#!/usr/bin/env python3
"""Generate Ep. 03 multi-host podcast audio, lip-sync envelopes, word captions,
warm Rhodes music bed with sidechain ducking, coin-drop clink & UI pop SFX,
and timeline.json for The Wealth Desk 3D studio renderer.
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
    "maya": {
        "name": "MAYA",
        "role": "Host · Wealth Analyst",
        "voice": "en-US-AvaMultilingualNeural",
        "color": "#34d399",
        "rate": "+4%",
        "pitch": "+0Hz",
    },
    "aarav": {
        "name": "AARAV",
        "role": "Market Strategist",
        "voice": "en-US-ChristopherNeural",
        "color": "#60a5fa",
        "rate": "+3%",
        "pitch": "-2Hz",
    },
    "elena": {
        "name": "ELENA",
        "role": "Behavioral Finance",
        "voice": "en-US-EmmaMultilingualNeural",
        "color": "#fb923c",
        "rate": "+2%",
        "pitch": "+1Hz",
    },
    "vikram": {
        "name": "VIKRAM",
        "role": "Veteran Investor",
        "voice": "en-US-BrianMultilingualNeural",
        "color": "#fbbf24",
        "rate": "-1%",
        "pitch": "-3Hz",
    },
}


def decode_audio_to_mono_f32(path: Path, sr: int = SR) -> np.ndarray:
    raw = subprocess.check_output(
        [
            "ffmpeg", "-y", "-i", str(path),
            "-f", "f32le", "-acodec", "pcm_f32le",
            "-ac", "1", "-ar", str(sr),
            "-loglevel", "error", "pipe:1",
        ]
    )
    return np.frombuffer(raw, dtype=np.float32).copy()


def write_wav_stereo(path: Path, left: np.ndarray, right: np.ndarray, sr: int = SR) -> None:
    stereo = np.stack([left, right], axis=1)
    stereo = np.clip(stereo, -0.99, 0.99)
    pcm = (stereo * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


async def synth_line(line: dict, idx: int) -> tuple[Path, list[dict]]:
    cfg = HOST_CONFIG[line["speaker"]]
    out_mp3 = AUDIO_DIR / f"{idx:02d}_{line['speaker']}.mp3"
    comm = edge_tts.Communicate(
        line["text"],
        voice=cfg["voice"],
        rate=cfg["rate"],
        pitch=cfg["pitch"],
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


def synth_rhodes_bed(duration_s: float, sr: int = SR) -> tuple[np.ndarray, np.ndarray]:
    """Synthesize a warm, mellow lo-fi Rhodes electric piano chord progression."""
    n = int(math.ceil(duration_s * sr))
    t = np.arange(n, dtype=np.float64) / sr
    out_l = np.zeros(n, dtype=np.float64)
    out_r = np.zeros(n, dtype=np.float64)

    # Warm Fmaj9 -> Em7 -> Dm9 -> Cmaj9 loop (gentle finance broadcast vibe)
    chords = [
        [174.61, 220.00, 261.63, 329.63, 392.00],
        [164.81, 196.00, 246.94, 293.66, 392.00],
        [146.83, 174.61, 220.00, 261.63, 329.63],
        [130.81, 164.81, 196.00, 246.94, 293.66],
    ]
    bar_s = 3.2
    num_bars = int(math.ceil(duration_s / bar_s)) + 1
    for b in range(num_bars):
        t0 = b * bar_s
        i0 = int(t0 * sr)
        i1 = min(n, int((t0 + bar_s + 0.6) * sr))
        if i0 >= n:
            break
        lt = np.arange(i1 - i0, dtype=np.float64) / sr
        env = (1.0 - np.exp(-lt * 18.0)) * np.exp(-lt * 0.85)
        chord = chords[b % len(chords)]
        sig_l = np.zeros_like(lt)
        sig_r = np.zeros_like(lt)
        for ci, freq in enumerate(chord):
            # Subtle tine overtone + warm sine body
            trem_l = 1.0 + 0.08 * np.sin(2.0 * np.pi * 2.1 * (t0 + lt))
            trem_r = 1.0 + 0.08 * np.sin(2.0 * np.pi * 2.1 * (t0 + lt) + 1.1)
            tone = (
                0.78 * np.sin(2.0 * np.pi * freq * lt)
                + 0.16 * np.sin(2.0 * np.pi * freq * 2.0 * lt) * np.exp(-lt * 3.2)
                + 0.05 * np.sin(2.0 * np.pi * freq * 3.0 * lt) * np.exp(-lt * 6.5)
            )
            pan = 0.35 + 0.3 * (ci / max(1, len(chord) - 1))
            sig_l += tone * env * trem_l * (1.0 - pan * 0.5)
            sig_r += tone * env * trem_r * (0.5 + pan * 0.5)
        # Soft bass root note
        root = chord[0] * 0.5
        bass = 0.45 * np.sin(2.0 * np.pi * root * lt) * (1.0 - np.exp(-lt * 25.0)) * np.exp(-lt * 0.65)
        out_l[i0:i1] += (sig_l / len(chord)) + bass
        out_r[i0:i1] += (sig_r / len(chord)) + bass

    # Gentle low-pass to keep vocal clarity spotless
    sos = butter(2, 1650.0, btype="low", fs=sr, output="sos")
    out_l = sosfilt(sos, out_l)
    out_r = sosfilt(sos, out_r)
    peak = max(1e-6, float(max(np.max(np.abs(out_l)), np.max(np.abs(out_r)))))
    return (out_l / peak * 0.24).astype(np.float32), (out_r / peak * 0.24).astype(np.float32)


def add_coin_clink(buf_l: np.ndarray, buf_r: np.ndarray, at_s: float, sr: int = SR, gain: float = 0.36) -> None:
    """Realistic multi-bounce metallic gold coin clink SFX onto a brass tray."""
    bounces = [(0.0, 1.0), (0.19, 0.58), (0.31, 0.32), (0.39, 0.16)]
    partials = [(2420, 0.45, 16), (3780, 0.35, 22), (5190, 0.28, 30), (6840, 0.18, 42)]
    for dt, amp in bounces:
        i0 = int((at_s + dt) * sr)
        dur_s = 0.45
        i1 = min(len(buf_l), i0 + int(dur_s * sr))
        if i0 >= len(buf_l) or i1 <= i0:
            continue
        lt = np.arange(i1 - i0, dtype=np.float64) / sr
        clink = np.zeros_like(lt)
        for freq, w, dec in partials:
            clink += w * np.sin(2.0 * np.pi * (freq + np.random.uniform(-35, 35)) * lt) * np.exp(-lt * dec)
        # Transient click
        clink += 0.35 * np.random.normal(0, 1, size=len(lt)) * np.exp(-lt * 220)
        sig = (clink * amp * gain).astype(np.float32)
        buf_l[i0:i1] += sig * 0.85
        buf_r[i0:i1] += sig * 1.0


def add_ui_pop(buf_l: np.ndarray, buf_r: np.ndarray, at_s: float, freq0: float = 520.0, freq1: float = 980.0, sr: int = SR, gain: float = 0.22) -> None:
    i0 = int(at_s * sr)
    dur_s = 0.11
    i1 = min(len(buf_l), i0 + int(dur_s * sr))
    if i0 >= len(buf_l) or i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float64) / sr
    freq = freq0 + (freq1 - freq0) * (lt / dur_s)
    phase = 2.0 * np.pi * np.cumsum(freq) / sr
    env = np.sin(np.pi * np.clip(lt / dur_s, 0.0, 1.0)) * np.exp(-lt * 10.0)
    sig = (np.sin(phase) * env * gain).astype(np.float32)
    buf_l[i0:i1] += sig
    buf_r[i0:i1] += sig


def add_bell_chime(buf_l: np.ndarray, buf_r: np.ndarray, at_s: float, sr: int = SR, gain: float = 0.24) -> None:
    i0 = int(at_s * sr)
    dur_s = 0.85
    i1 = min(len(buf_l), i0 + int(dur_s * sr))
    if i0 >= len(buf_l) or i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float64) / sr
    sig = (
        0.65 * np.sin(2.0 * np.pi * 1046.5 * lt) * np.exp(-lt * 4.5)
        + 0.35 * np.sin(2.0 * np.pi * 2093.0 * lt) * np.exp(-lt * 7.2)
        + 0.18 * np.sin(2.0 * np.pi * 3136.0 * lt) * np.exp(-lt * 11.0)
    ) * gain
    buf_l[i0:i1] += sig.astype(np.float32)
    buf_r[i0:i1] += sig.astype(np.float32)


def compute_rms_envelope(samples: np.ndarray, total_frames: int, sr: int = SR, fps: int = FPS) -> list[float]:
    hop = sr / fps
    vals = []
    for f in range(total_frames):
        i0 = int(f * hop)
        i1 = int(min(len(samples), (f + 1) * hop))
        if i1 <= i0:
            vals.append(0.0)
            continue
        rms = float(np.sqrt(np.mean(samples[i0:i1] ** 2)))
        vals.append(rms)
    arr = np.array(vals, dtype=np.float64)
    p95 = max(1e-5, float(np.percentile(arr[arr > 0.005], 95)) if np.any(arr > 0.005) else 1.0)
    norm = np.clip(arr / p95, 0.0, 1.0)
    # Mild temporal smoothing so lips open/close cleanly
    out = np.zeros_like(norm)
    prev = 0.0
    for i, x in enumerate(norm):
        alpha = 0.68 if x > prev else 0.42
        prev = prev + alpha * (x - prev)
        out[i] = prev
    return [round(float(v), 3) for v in out]


async def main() -> None:
    np.random.seed(42)
    script = json.loads((ROOT / "script.json").read_text())

    # 1. Synthesize all lines
    print("Synthesizing 4-host neural TTS...")
    segments = []
    cursor = 0.45  # brief studio breath-in before Maya speaks
    voice_tracks_meta = []
    coin_drop_time = None
    like_time = None
    subscribe_time = None

    for idx, line in enumerate(script):
        mp3_path, words = await synth_line(line, idx)
        pcm = decode_audio_to_mono_f32(mp3_path)
        # Trim very quiet leading/trailing silence (< -48 dB) while preserving natural breath
        amp = np.abs(pcm)
        nz = np.where(amp > 0.004)[0]
        trim_start = max(0, int(nz[0]) - int(0.04 * SR)) if len(nz) else 0
        trim_end = min(len(pcm), int(nz[-1]) + int(0.08 * SR)) if len(nz) else len(pcm)
        shift_s = trim_start / SR
        pcm = pcm[trim_start:trim_end]
        # Peak-normalize each speaker clip for balanced broadcast levels
        pk = float(np.max(np.abs(pcm))) if len(pcm) else 1.0
        if pk > 1e-4:
            pcm = pcm * (0.86 / pk)

        dur_s = len(pcm) / SR
        start_s = cursor
        end_s = start_s + dur_s

        shifted_words = []
        for w in words:
            ws = max(start_s, start_s + w["offset"] - shift_s)
            we = min(end_s, ws + max(0.06, w["duration"]))
            clean_w = w["word"].strip().lower().strip(".,!?—-")
            shifted_words.append({
                "word": w["word"],
                "start": round(ws, 3),
                "end": round(we, 3),
            })
            # Match FIRST occurrence only for CTA SFX/pop-ups
            if line.get("cta"):
                if like_time is None and clean_w == "like":
                    like_time = round(ws, 3)
                if subscribe_time is None and clean_w == "subscribe":
                    subscribe_time = round(ws, 3)

        if line.get("drop_coin") and coin_drop_time is None:
            coin_drop_time = round(start_s + 0.55, 3)

        seg = {
            "id": line["id"],
            "speaker": line["speaker"],
            "name": HOST_CONFIG[line["speaker"]]["name"],
            "role": HOST_CONFIG[line["speaker"]]["role"],
            "color": HOST_CONFIG[line["speaker"]]["color"],
            "emotion": line["emotion"],
            "screen_mode": line["screen_mode"],
            "camera": line["camera"],
            "cta": bool(line.get("cta", False)),
            "text": line["text"],
            "start": round(start_s, 3),
            "end": round(end_s, 3),
            "words": shifted_words,
        }
        segments.append(seg)
        voice_tracks_meta.append((line["speaker"], start_s, pcm))
        print(f"  [{seg['start']:5.2f}s - {seg['end']:5.2f}s] {seg['name']:6s} | {line['screen_mode']:16s} | {line['text'][:52]}...")
        cursor = end_s + float(line.get("pause_after", 0.25))

    total_duration = round(cursor + 0.9, 3)
    total_samples = int(math.ceil(total_duration * SR))
    total_frames = int(math.ceil(total_duration * FPS))

    # 2. Mix per-host stems and compute lip-sync envelopes
    per_host_pcm = {k: np.zeros(total_samples, dtype=np.float32) for k in HOST_CONFIG}
    speech_mix = np.zeros(total_samples, dtype=np.float32)
    for spk, st, pcm in voice_tracks_meta:
        i0 = int(st * SR)
        i1 = min(total_samples, i0 + len(pcm))
        per_host_pcm[spk][i0:i1] += pcm[: i1 - i0]
        speech_mix[i0:i1] += pcm[: i1 - i0]

    lipsync = {spk: compute_rms_envelope(per_host_pcm[spk], total_frames) for spk in HOST_CONFIG}

    # 3. Synthesize Rhodes music bed with sidechain ducking
    bed_l, bed_r = synth_rhodes_bed(total_duration)
    # Sidechain envelope from speech RMS
    win = int(0.06 * SR)
    speech_abs = np.abs(speech_mix)
    env_sc = np.convolve(speech_abs, np.ones(win) / win, mode="same")
    duck = np.clip(1.0 - env_sc * 5.2, 0.28, 1.0)
    # Smooth fade in/out on bed
    fade_in = np.clip(np.arange(total_samples) / (0.8 * SR), 0.0, 1.0)
    fade_out = np.clip((total_samples - np.arange(total_samples)) / (1.8 * SR), 0.0, 1.0)
    bed_gain = duck * fade_in * fade_out
    mix_l = speech_mix + bed_l * bed_gain
    mix_r = speech_mix + bed_r * bed_gain

    # 4. Add SFX (coin drop + UI pops on chart reveals + CTA pops/bell)
    if coin_drop_time is not None:
        add_coin_clink(mix_l, mix_r, coin_drop_time + 0.56)  # synced to rigid-body table impact!
    for seg in segments:
        if seg["screen_mode"] in ("loan_breakdown", "depreciation", "compounding_bars", "million_reveal", "rule_card"):
            add_ui_pop(mix_l, mix_r, seg["start"] + 0.04, 480, 760, gain=0.14)
    if like_time is not None:
        add_ui_pop(mix_l, mix_r, like_time, 580, 1080, gain=0.22)
    if subscribe_time is not None:
        add_ui_pop(mix_l, mix_r, subscribe_time, 660, 1280, gain=0.22)
        add_bell_chime(mix_l, mix_r, subscribe_time + 0.16, gain=0.20)

    # 5. Write raw master WAV, then loudness-normalize to -14 LUFS via ffmpeg
    raw_wav = AUDIO_DIR / "master_raw.wav"
    master_wav = AUDIO_DIR / "master.wav"
    master_mp3 = AUDIO_DIR / "master.mp3"
    write_wav_stereo(raw_wav, mix_l, mix_r, SR)

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_wav),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-ar", str(SR), "-ac", "2",
            str(master_wav), "-loglevel", "error",
        ],
        check=True,
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(master_wav),
            "-codec:a", "libmp3lame", "-b:a", "192k",
            str(master_mp3), "-loglevel", "error",
        ],
        check=True,
    )

    # 6. Export SRT captions file for YouTube CC
    def fmt_srt_time(sec: float) -> str:
        ms = int(round(sec * 1000))
        h = ms // 3_600_000
        ms %= 3_600_000
        m = ms // 60_000
        ms %= 60_000
        s = ms // 1000
        ms %= 1000
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    srt_lines = []
    cue_idx = 1
    for seg in segments:
        words = seg["words"]
        chunk_size = 9
        for i in range(0, len(words), chunk_size):
            chunk = words[i:i + chunk_size]
            if not chunk:
                continue
            text = " ".join(w["word"] for w in chunk)
            prefix = f"[{seg['name']}] " if i == 0 else ""
            srt_lines.append(
                f"{cue_idx}\n{fmt_srt_time(chunk[0]['start'])} --> {fmt_srt_time(chunk[-1]['end'])}\n{prefix}{text}\n"
            )
            cue_idx += 1
    (ROOT / "out" / "captions_ep03.srt").write_text("\n".join(srt_lines))

    # 7. Save timeline.json
    timeline = {
        "episode": "Ep. 03",
        "title": "The $48,000 Car Payment Mistake",
        "fps": FPS,
        "duration": total_duration,
        "total_frames": total_frames,
        "events": {
            "coin_drop_time": coin_drop_time,
            "like_time": like_time,
            "subscribe_time": subscribe_time,
        },
        "hosts": HOST_CONFIG,
        "segments": segments,
        "lipsync": lipsync,
    }
    (ROOT / "timeline.json").write_text(json.dumps(timeline, indent=2))
    print(f"\nDONE! Total duration: {total_duration:.2f}s ({total_frames} frames @ {FPS}fps)")
    print(f"Events: coin_drop={coin_drop_time}, like={like_time}, subscribe={subscribe_time}")


if __name__ == "__main__":
    asyncio.run(main())
