#!/usr/bin/env python3
"""upgrade_video.py — The Wealth Desk Ep. 04 (Upgraded v2: Blender 4.0 + Manim v0.22)
Splices the 6 animated Manim scenes + headless Blender 4.0 3D vault reveal directly into
the exact timeline.json segments (zero audio/caption drift!), burns in uppercase ASS subtitles,
and produces:
  - the_wealth_desk_ep04_master.mp4 (<45 MB, 1280x720, -14.0 LUFS)
  - the_wealth_desk_ep04_email.mp4  (<13 MB, 640x360, full 25:26 review cut)
"""
import json
import subprocess
from pathlib import Path

ROOT = Path("/home/antigravity/yt_wealth_desk_ep04")
CLIPS = ROOT / "assets" / "clips"
UP_CLIPS = ROOT / "assets" / "clips_v2"
UP_CLIPS.mkdir(parents=True, exist_ok=True)
SCENES = ROOT / "assets" / "scenes"
BLENDER_DIR = ROOT / "assets" / "blender_frames"
MANIM_DIR = ROOT / "assets" / "manim_media" / "videos" / "build_manim" / "720p15"
MASTER_WAV = ROOT / "assets" / "audio" / "master_14lufs.wav"
ASS_PATH = ROOT / "captions_ep04.ass"
TIMELINE = json.loads((ROOT / "timeline.json").read_text())
TOTAL_DUR = TIMELINE["total_duration"]
FPS = 15

def get_dur(p: Path) -> float:
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(p)
    ]).decode().strip())

def build_blender_clip() -> Path:
    out = UP_CLIPS / "blender_vault_3d.mp4"
    lbl_file = UP_CLIPS / "blender_lbl_title.txt"
    lbl_file.write_text("THE WEALTH DESK  ·  VERIFIED 3D BREAKDOWN: $1,437,170")
    lbl_sub = UP_CLIPS / "blender_lbl_sub.txt"
    lbl_sub.write_text("401(k) $798,032   ·   ROTH $248,806   ·   HSA $134,925   ·   BROKERAGE $255,407")
    t_esc = str(lbl_file).replace(":", "\\:")
    s_esc = str(lbl_sub).replace(":", "\\:")
    font = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
    vf = (
        f"scale=1280:720:flags=lanczos,hqdn3d=2.0:1.6:4.5:4.0,minterpolate=fps={FPS}:mi_mode=blend,"
        f"drawtext=fontfile={font}:textfile='{t_esc}':x=w-text_w-48:y=44:fontsize=24:fontcolor=0x34D399:"
        f"box=1:boxcolor=0x0B1220@0.76:boxborderw=10:enable='between(t,0.2,4.0)',"
        f"drawtext=fontfile={font}:textfile='{s_esc}':x=w-text_w-48:y=96:fontsize=18:fontcolor=0xFBBF24:"
        f"box=1:boxcolor=0x0B1220@0.72:boxborderw=8:enable='between(t,0.5,4.0)',"
        f"fade=t=in:st=0:d=0.35,fade=t=out:st=3.65:d=0.35,format=yuv420p"
    )
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-framerate", "4",
        "-i", str(BLENDER_DIR / "frame_%04d.png"),
        "-vf", vf,
        "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
        "-pix_fmt", "yuv420p", "-an",
        str(out),
    ], check=True)
    print(f"Built Blender 3D clip: {out.name} ({get_dur(out):.2f}s)")
    return out

def fit_animated_clip(src_mp4: Path, target_dur: float, out_mp4: Path, chapter_label: str = "", prepend_mp4: Path = None):
    """Plays animated clip once, gently holds the final settled frame to hit target_dur exactly."""
    font = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
    if prepend_mp4 is not None:
        pdur = get_dur(prepend_mp4)
        mdur = get_dur(src_mp4)
        rem = max(0.2, target_dur - pdur - mdur)
        # Stitch prepend + main + tpad hold
        lbl_filter = ""
        if chapter_label:
            tf = UP_CLIPS / f"lbl_{out_mp4.stem}.txt"
            tf.write_text(chapter_label)
            tf_esc = str(tf).replace(":", "\\:")
            lbl_filter = f",drawtext=fontfile={font}:textfile='{tf_esc}':x=42:y=28:fontsize=20:fontcolor=0xFBBF24:box=1:boxcolor=0x0B1220@0.78:boxborderw=10:enable='between(t,0.2,3.8)'"
        fc = (
            f"[0:v]fps={FPS},scale=1280:720,format=yuv420p[v0];"
            f"[1:v]fps={FPS},scale=1280:720,format=yuv420p,tpad=stop_mode=clone:stop_duration={rem:.3f}[v1];"
            f"[v0][v1]concat=n=2:v=1:a=0,trim=duration={target_dur:.3f},setpts=PTS-STARTPTS,"
            f"fade=t=out:st={max(0, target_dur-0.3):.2f}:d=0.3{lbl_filter}[outv]"
        )
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(prepend_mp4), "-i", str(src_mp4),
            "-filter_complex", fc, "-map", "[outv]",
            "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-pix_fmt", "yuv420p", "-an", str(out_mp4)
        ], check=True)
    else:
        sdur = get_dur(src_mp4)
        pad = max(0.0, target_dur - sdur)
        vf = f"fps={FPS},scale=1280:720,format=yuv420p,tpad=stop_mode=clone:stop_duration={pad:.3f},trim=duration={target_dur:.3f},setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.28,fade=t=out:st={max(0, target_dur-0.28):.2f}:d=0.28"
        if chapter_label:
            tf = UP_CLIPS / f"lbl_{out_mp4.stem}.txt"
            tf.write_text(chapter_label)
            tf_esc = str(tf).replace(":", "\\:")
            vf += f",drawtext=fontfile={font}:textfile='{tf_esc}':x=42:y=28:fontsize=20:fontcolor=0xFBBF24:box=1:boxcolor=0x0B1220@0.78:boxborderw=10:enable='between(t,0.2,3.8)'"
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(src_mp4), "-vf", vf,
            "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-pix_fmt", "yuv420p", "-an", str(out_mp4)
        ], check=True)

def main():
    blender_mp4 = build_blender_clip()
    manim_map = {
        "phone_reveal": MANIM_DIR / "ManimPhoneReveal.mp4",
        "first_100k_card": MANIM_DIR / "ManimFirst100K.mp4",
        "mistake_fee_card": MANIM_DIR / "ManimMistakeFee.mp4",
        "march_2020_card": MANIM_DIR / "ManimMarch2020.mp4",
        "compounding_curve_card": MANIM_DIR / "ManimCompounding.mp4",
        "bmw_vs_honda_card": MANIM_DIR / "ManimBMWShowdown.mp4",
    }
    for k, p in manim_map.items():
        assert p.exists(), f"Missing Manim clip: {p}"
        print(f"  Verified Manim clip: {p.name} ({get_dur(p):.2f}s)")

    seg_files = []
    cursor = 0.0
    for ci, ch in enumerate(TIMELINE["chapters"]):
        next_start = TIMELINE["chapters"][ci + 1]["start"] if ci + 1 < len(TIMELINE["chapters"]) else TOTAL_DUR
        block_dur = max(0.5, next_start - cursor)
        plates = ch["plate_seq"]
        per = block_dur / len(plates)
        for pi, pname in enumerate(plates):
            orig = CLIPS / f"seg_{ci+1:02d}_{pi+1:02d}_{pname}.mp4"
            lbl = f"CH {ci+1:02d}  ·  {ch['title'].upper()}" if pi == 0 else ""
            if pname in manim_map:
                out = UP_CLIPS / f"v2_{ci+1:02d}_{pi+1:02d}_{pname}.mp4"
                prepend = blender_mp4 if pname == "phone_reveal" else None
                print(f"  [V2 ANIM] {out.name} ({per:.2f}s) {'[BLENDER+MANIM]' if prepend else '[MANIM]'}")
                fit_animated_clip(manim_map[pname], per, out, lbl, prepend_mp4=prepend)
                seg_files.append(out)
            else:
                assert orig.exists(), f"Missing cached clip: {orig}"
                seg_files.append(orig)
        cursor = next_start

    # Concatenate lossless stream copy
    concat_txt = UP_CLIPS / "concat_v2.txt"
    concat_txt.write_text("\n".join(f"file '{p}'" for p in seg_files) + "\n")
    raw_v2 = UP_CLIPS / "raw_video_v2.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
        "-i", str(concat_txt), "-c", "copy", str(raw_v2)
    ], check=True)

    # Encode <45 MB master MP4 with burned-in uppercase subtitles
    master_aud_k = 72
    master_total_k = int((42.0 * 8192) / TOTAL_DUR)
    master_vid_k = max(110, min(260, master_total_k - master_aud_k))
    master_v2 = ROOT / "the_wealth_desk_ep04_master.mp4"
    ass_esc = str(ASS_PATH).replace("\\", "/").replace(":", "\\:")
    print(f"Encoding V2 master ({master_vid_k}k video + {master_aud_k}k audio)...")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(raw_v2), "-i", str(MASTER_WAV),
        "-vf", f"ass='{ass_esc}'",
        "-c:v", "libx264", "-preset", "medium", "-tune", "animation",
        "-b:v", f"{master_vid_k}k", "-maxrate", f"{int(master_vid_k*1.6)}k", "-bufsize", f"{master_vid_k*3}k",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", f"{master_aud_k}k", "-ac", "2", "-ar", "48000",
        "-movflags", "+faststart", "-shortest",
        str(master_v2),
    ], check=True)
    m_mb = master_v2.stat().st_size / (1024 * 1024)
    print(f"BUILT V2 MASTER: {master_v2.name} -> {m_mb:.2f} MB")

    # Safety tighten if ever >47 MB
    if m_mb > 47.0:
        tight_k = max(95, int(master_vid_k * (42.0 / m_mb)))
        tmp = ROOT / "the_wealth_desk_ep04_master_tmp.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(raw_v2), "-i", str(MASTER_WAV),
            "-vf", f"ass='{ass_esc}'",
            "-c:v", "libx264", "-preset", "medium", "-tune", "animation",
            "-b:v", f"{tight_k}k", "-maxrate", f"{int(tight_k*1.4)}k", "-bufsize", f"{tight_k*2}k",
            "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "64k", "-ac", "2", "-ar", "48000",
            "-movflags", "+faststart", "-shortest",
            str(tmp),
        ], check=True)
        tmp.replace(master_v2)
        print(f"TIGHTENED V2 MASTER: {master_v2.stat().st_size/(1024*1024):.2f} MB")

    # Re-encode <13 MB Gmail copy
    email_aud_k = 32
    email_total_k = int((11.5 * 8192) / TOTAL_DUR)
    email_vid_k = max(24, min(64, email_total_k - email_aud_k))
    email_v2 = ROOT / "the_wealth_desk_ep04_email.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(master_v2),
        "-vf", "scale=640:360:flags=lanczos",
        "-c:v", "libx264", "-preset", "medium", "-tune", "animation",
        "-b:v", f"{email_vid_k}k", "-maxrate", f"{int(email_vid_k*1.5)}k", "-bufsize", f"{email_vid_k*3}k",
        "-pix_fmt", "yuv420p", "-r", "10",
        "-c:a", "aac", "-b:a", f"{email_aud_k}k", "-ac", "1", "-ar", "24000",
        "-movflags", "+faststart",
        str(email_v2),
    ], check=True)
    print(f"BUILT V2 EMAIL COPY: {email_v2.name} -> {email_v2.stat().st_size/(1024*1024):.2f} MB")

    # Extract 4 post-burn V2 QA frames covering Blender + Manim highlights!
    qa = ROOT / "assets" / "qa"
    ch01_p3 = TIMELINE["chapters"][0]["start"] + (TIMELINE["chapters"][1]["start"] / 3) * 2
    ch12_s = TIMELINE["chapters"][11]["start"]
    ch13_s = TIMELINE["chapters"][12]["start"]
    for tag, sec in [
        ("v2_blender_3d", int(ch01_p3 + 2.5)),
        ("v2_manim_phone", int(ch01_p3 + 11.0)),
        ("v2_manim_compounding", int(ch12_s + 8.5)),
        ("v2_manim_bmw", int(ch13_s + 6.5)),
    ]:
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-ss", str(sec),
            "-i", str(master_v2), "-frames:v", "1", str(qa / f"{tag}.jpg")
        ], check=True)
    print("Extracted 4 V2 QA frames!")

if __name__ == "__main__":
    main()
