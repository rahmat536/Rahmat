#!/usr/bin/env python3
"""render_video.py — The Wealth Desk Ep. 04
Renders 16 chapters with alternating smooth Ken Burns push-in / pan / zoom-out motion,
subtle atmospheric cross-fades, subtle chapter title badges, and burned-in ASS captions.
Produces:
  1. ep04_master.mp4 (1280x720, <46 MB target for Apps Script Drive auto-upload!)
  2. ep04_email.mp4  (640x360, <13 MB target for Gmail review attachment!)
"""
import json
import math
import subprocess
from pathlib import Path

ROOT = Path("/home/antigravity/yt_wealth_desk_ep04")
SCENES = ROOT / "assets" / "scenes"
CLIPS = ROOT / "assets" / "clips"
CLIPS.mkdir(parents=True, exist_ok=True)
MASTER_WAV = ROOT / "assets" / "audio" / "master_14lufs.wav"
ASS_PATH = ROOT / "captions_ep04.ass"

TIMELINE = json.loads((ROOT / "timeline.json").read_text())
TOTAL_DUR = TIMELINE["total_duration"]
FPS = 15  # Silky smooth Ken Burns on 2D storybook plates & keeps 21+ min crisp under 50 MB!

def render_segment(img_path: Path, dur: float, out_mp4: Path, motion_idx: int, label_text: str = ""):
    n_frames = max(1, int(round(dur * FPS)))
    # Smooth subtle Ken Burns motion profiles (alternates so every shot feels alive & fresh)
    mode = motion_idx % 4
    if mode == 0:  # gentle zoom in center
        z_expr = f"1.0+0.055*(on/{n_frames})"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih/2-(ih/zoom/2)"
    elif mode == 1:  # gentle zoom out center
        z_expr = f"1.055-0.055*(on/{n_frames})"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih/2-(ih/zoom/2)"
    elif mode == 2:  # slow pan left -> right at slight zoom
        z_expr = "1.05"
        x_expr = f"(iw-iw/zoom)*(on/{n_frames})"
        y_expr = "ih/2-(ih/zoom/2)"
    else:  # slow pan right -> left at slight zoom
        z_expr = "1.05"
        x_expr = f"(iw-iw/zoom)*(1-on/{n_frames})"
        y_expr = "ih/2-(ih/zoom/2)"

    vf_parts = [
        f"scale=1600:900:flags=lanczos",
        f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={n_frames}:s=1280x720:fps={FPS}",
        "format=yuv420p",
    ]
    # Gentle fade in/out for calm storybook pacing
    fd = min(0.32, dur * 0.15)
    vf_parts.append(f"fade=t=in:st=0:d={fd:.2f},fade=t=out:st={max(0, dur-fd):.2f}:d={fd:.2f}")

    # Clean chapter pill badge for first 3.6s of each chapter (textfile avoids apostrophe/colon escaping bugs!)
    if label_text:
        tf = CLIPS / f"lbl_{out_mp4.stem}.txt"
        tf.write_text(label_text)
        tf_esc = str(tf).replace("\\", "/").replace(":", "\\:")
        vf_parts.append(
            f"drawtext=fontfile=/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf:"
            f"textfile='{tf_esc}':x=42:y=28:fontsize=20:fontcolor=0xFBBF24:"
            f"box=1:boxcolor=0x0B1220@0.78:boxborderw=10:"
            f"enable='between(t,0.2,3.8)'"
        )

    vf = ",".join(vf_parts)
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-i", str(img_path),
        "-t", f"{dur:.3f}",
        "-vf", vf,
        "-r", str(FPS),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
        "-pix_fmt", "yuv420p", "-an",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)

def main():
    print(f"Total duration from timeline.json: {TOTAL_DUR:.2f}s ({TOTAL_DUR/60:.2f} min)")
    seg_files = []
    # Build shot list covering exact gaps + tail so video matches master audio length to the frame
    cursor = 0.0
    motion_idx = 0

    for ci, ch in enumerate(TIMELINE["chapters"]):
        next_start = TIMELINE["chapters"][ci + 1]["start"] if ci + 1 < len(TIMELINE["chapters"]) else TOTAL_DUR
        block_dur = max(0.5, next_start - cursor)
        plates = ch["plate_seq"]
        n_p = len(plates)
        per = block_dur / n_p

        for pi, pname in enumerate(plates):
            img_path = SCENES / f"{pname}.jpg"
            assert img_path.exists(), f"Missing scene image: {img_path}"
            seg_out = CLIPS / f"seg_{ci+1:02d}_{pi+1:02d}_{pname}.mp4"
            lbl = f"CH {ci+1:02d}  ·  {ch['title'].upper()}" if pi == 0 else ""
            if seg_out.exists() and seg_out.stat().st_size > 20000:
                print(f"  CACHED {seg_out.name} ({per:.2f}s)")
            else:
                print(f"  Rendering {seg_out.name} ({per:.2f}s) {lbl}")
                render_segment(img_path, per, seg_out, motion_idx, lbl)
            seg_files.append(seg_out)
            motion_idx += 1
        cursor = next_start

    # Concatenate all raw video segments (lossless stream copy)
    concat_txt = CLIPS / "concat_video.txt"
    concat_txt.write_text("\n".join(f"file '{p}'" for p in seg_files) + "\n")
    raw_video = CLIPS / "raw_video.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
        "-i", str(concat_txt), "-c", "copy", str(raw_video)
    ], check=True)

    # Calculate exact video bitrate budgets so master < 44 MB and email < 12.5 MB!
    # Master (Drive auto-upload limit < 50 MB):
    # total kbps = 42 MB * 8192 / TOTAL_DUR
    master_aud_k = 72
    master_total_k = int((42.0 * 8192) / TOTAL_DUR)
    master_vid_k = max(110, min(260, master_total_k - master_aud_k))
    print(f"Master target bitrates: video={master_vid_k}k, audio={master_aud_k}k (est ~{(master_vid_k+master_aud_k)*TOTAL_DUR/8192:.1f} MB)")

    master_mp4 = ROOT / "the_wealth_desk_ep04_master.mp4"
    ass_escaped = str(ASS_PATH).replace("\\", "/").replace(":", "\\:")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(raw_video), "-i", str(MASTER_WAV),
        "-vf", f"ass='{ass_escaped}'",
        "-c:v", "libx264", "-preset", "medium", "-tune", "animation",
        "-b:v", f"{master_vid_k}k", "-maxrate", f"{int(master_vid_k*1.6)}k", "-bufsize", f"{master_vid_k*3}k",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", f"{master_aud_k}k", "-ac", "2", "-ar", "48000",
        "-movflags", "+faststart", "-shortest",
        str(master_mp4),
    ], check=True)
    m_mb = master_mp4.stat().st_size / (1024 * 1024)
    print(f"BUILT MASTER: {master_mp4.name} -> {m_mb:.2f} MB")

    # Safety re-encode if somehow > 48 MB
    if m_mb > 48.0:
        print("Master >48 MB, tightening bitrate...")
        tight_k = max(90, int(master_vid_k * (43.0 / m_mb)))
        tmp = ROOT / "the_wealth_desk_ep04_master_tight.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(raw_video), "-i", str(MASTER_WAV),
            "-vf", f"ass='{ass_escaped}'",
            "-c:v", "libx264", "-preset", "medium", "-tune", "animation",
            "-b:v", f"{tight_k}k", "-maxrate", f"{int(tight_k*1.4)}k", "-bufsize", f"{tight_k*2}k",
            "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "64k", "-ac", "2", "-ar", "48000",
            "-movflags", "+faststart", "-shortest",
            str(tmp),
        ], check=True)
        tmp.replace(master_mp4)
        print(f"TIGHTENED MASTER: {master_mp4.stat().st_size / (1024*1024):.2f} MB")

    # Email Review Copy (640x360, mono 32k AAC, strictly < 14 MB for Gmail!)
    email_aud_k = 32
    email_total_k = int((11.5 * 8192) / TOTAL_DUR)
    email_vid_k = max(24, min(64, email_total_k - email_aud_k))
    print(f"Email copy target bitrates: video={email_vid_k}k, audio={email_aud_k}k (est ~{(email_vid_k+email_aud_k)*TOTAL_DUR/8192:.1f} MB)")

    email_mp4 = ROOT / "the_wealth_desk_ep04_email.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(master_mp4),
        "-vf", "scale=640:360:flags=lanczos",
        "-c:v", "libx264", "-preset", "medium", "-tune", "animation",
        "-b:v", f"{email_vid_k}k", "-maxrate", f"{int(email_vid_k*1.5)}k", "-bufsize", f"{email_vid_k*3}k",
        "-pix_fmt", "yuv420p", "-r", "10",
        "-c:a", "aac", "-b:a", f"{email_aud_k}k", "-ac", "1", "-ar", "24000",
        "-movflags", "+faststart",
        str(email_mp4),
    ], check=True)
    e_mb = email_mp4.stat().st_size / (1024 * 1024)
    print(f"BUILT EMAIL COPY: {email_mp4.name} -> {e_mb:.2f} MB")

    # Also grab 3 post-burn QA frames (0:15, 08:30, 17:30) from final master to verify subtitles & framing!
    qa_dir = ROOT / "assets" / "qa"
    for tag, sec in [("burn_01_open", 15), ("burn_02_mid", int(TOTAL_DUR * 0.48)), ("burn_03_climax", int(TOTAL_DUR * 0.85))]:
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-ss", str(sec),
            "-i", str(master_mp4), "-frames:v", "1", str(qa_dir / f"{tag}.jpg")
        ], check=True)
    print("Extracted 3 post-burn QA frames from master MP4.")

if __name__ == "__main__":
    main()
