#!/usr/bin/env python3
import json, subprocess
from pathlib import Path
import numpy as np
import soundfile as sf

ROOT = Path("/home/antigravity/yt_wealth_desk_ep04")
AUDIO_DIR = ROOT / "assets" / "audio"
MUSIC_WAV = ROOT / "assets" / "music" / "piano_bed_dm.wav"
SFX_DIR = ROOT / "assets" / "sfx"
SR = 48000

tl = json.loads((ROOT / "timeline.json").read_text())
timeline = tl["chapters"]

print("Loading voice & piano bed...", flush=True)
v_data, _ = sf.read(str(AUDIO_DIR / "voice_full.wav"), dtype="float32")
if v_data.ndim > 1:
    v_data = v_data[:, 0]
m_data, _ = sf.read(str(MUSIC_WAV), dtype="float32")
n = len(v_data)
m_data = m_data[:n]
if len(m_data) < n:
    m_data = np.pad(m_data, ((0, n - len(m_data)), (0, 0)))

print("Computing fast O(N) RMS ducking envelope...", flush=True)
win = int(0.35 * SR)
sq = np.square(v_data, dtype=np.float64)
cs = np.concatenate(([0.0], np.cumsum(sq)))
half = win // 2
idx = np.arange(n)
lo = np.clip(idx - half, 0, n)
hi = np.clip(idx + half, 0, n)
rms = np.sqrt((cs[hi] - cs[lo]) / np.maximum(1, hi - lo)).astype(np.float32)

speech_mask = np.clip((rms - 0.015) / 0.06, 0.0, 1.0)
music_gain = 0.21 * (1.0 - speech_mask) + 0.09 * speech_mask
mix = np.empty((n, 2), dtype=np.float32)
mix[:, 0] = v_data * 0.92 + m_data[:, 0] * music_gain
mix[:, 1] = v_data * 0.92 + m_data[:, 1] * music_gain

sfx_map = [
    (timeline[0]["start"] + 4.8, "folder_thud", 0.18),
    (timeline[0]["start"] + 21.5, "glass_clink", 0.20),
    (timeline[0]["start"] + 42.0, "phone_buzz", 0.15),
    (timeline[2]["start"] + 18.0, "checkbox_click", 0.18),
    (timeline[5]["start"] + 38.0, "milestone_chime", 0.16),
    (timeline[11]["start"] + 24.0, "milestone_chime", 0.17),
    (timeline[13]["start"] + 24.0, "phone_buzz", 0.15),
    (timeline[15]["start"] + 8.0, "lamp_click", 0.20),
]
for ts, sname, gain in sfx_map:
    s_arr, _ = sf.read(str(SFX_DIR / f"{sname}.wav"), dtype="float32")
    i0 = int(ts * SR)
    m = min(len(s_arr), n - i0)
    if i0 >= 0 and m > 0:
        mix[i0:i0+m, 0] += s_arr[:m] * gain
        mix[i0:i0+m, 1] += s_arr[:m] * gain

pre_wav = AUDIO_DIR / "mix_pre_norm.wav"
print("Writing pre-norm mix...", flush=True)
sf.write(str(pre_wav), np.clip(mix, -0.99, 0.99), SR, subtype="PCM_16")

master_wav = AUDIO_DIR / "master_14lufs.wav"
print("Applying ffmpeg loudnorm -14 LUFS...", flush=True)
subprocess.run([
    "ffmpeg", "-y", "-loglevel", "error", "-i", str(pre_wav),
    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
    "-ar", str(SR), "-ac", "2", str(master_wav)
], check=True)
print(f"DONE: {master_wav} ({master_wav.stat().st_size // (1024*1024)} MB)", flush=True)

res = subprocess.run([
    "ffmpeg", "-hide_banner", "-i", str(master_wav),
    "-af", "ebur128=framelog=verbose", "-f", "null", "-"
], capture_output=True, text=True)
for ln in res.stderr.splitlines()[-15:]:
    if any(k in ln for k in ("I:", "Peak:", "LRA:", "Threshold:")):
        print(" ", ln.strip(), flush=True)
