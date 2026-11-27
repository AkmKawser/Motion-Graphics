import argparse
import subprocess
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
MANIM_DIR = Path(__file__).resolve().parent
RENDERS_DIR = MANIM_DIR / "renders"
SOURCE_VIDEO = ROOT_DIR / "Projects" / "Project-1" / "Videos" / "video-1.mp4"
OUTPUT_VIDEO = ROOT_DIR / "Projects" / "Project-1" / "Videos" / "video-1-animated.mp4"

FADE_DUR = 0.30

# Preview window: 65.00s -> 105.00s (40.00s duration)
# Demonstrates two full professor -> Manim -> professor cutaway cycles:
# 1) 65.00 - 69.50 (4.50s): Professor introduces Component 1
# 2) 69.50 - 86.60 (17.10s): Manim Cutaway 1 (1. Discipline & Manners)
# 3) 86.60 - 89.50 (2.90s): Professor transitions to Component 2 ("Secondly...")
# 4) 89.50 - 101.60 (12.10s): Manim Cutaway 2 (2. Excellence in Education)
# 5) 101.60 - 105.00 (3.40s): Professor transitions to Component 3 ("Thirdly...")
PREVIEW_START = 65.00
PREVIEW_END = 105.00
PREVIEW_SEGMENTS = [
    {"type": "prof", "start": 65.00, "end": 69.50, "fade_in": False, "fade_out": True},
    {"type": "manim", "clip": RENDERS_DIR / "component1.mp4", "duration": 17.10, "fade_in": True, "fade_out": True},
    {"type": "prof", "start": 86.60, "end": 89.50, "fade_in": True, "fade_out": True},
    {"type": "manim", "clip": RENDERS_DIR / "component2.mp4", "duration": 12.10, "fade_in": True, "fade_out": True},
    {"type": "prof", "start": 101.60, "end": 105.00, "fade_in": True, "fade_out": False},
]

# Full video timeline: 0.00s -> 199.04s (all 5 key-point cutaways)
FULL_START = 0.00
FULL_END = 199.04
FULL_SEGMENTS = [
    {"type": "prof", "start": 0.00, "end": 69.50, "fade_in": False, "fade_out": True},
    {"type": "manim", "clip": RENDERS_DIR / "component1.mp4", "duration": 17.10, "fade_in": True, "fade_out": True},
    {"type": "prof", "start": 86.60, "end": 89.50, "fade_in": True, "fade_out": True},
    {"type": "manim", "clip": RENDERS_DIR / "component2.mp4", "duration": 12.10, "fade_in": True, "fade_out": True},
    {"type": "prof", "start": 101.60, "end": 111.40, "fade_in": True, "fade_out": True},
    {"type": "manim", "clip": RENDERS_DIR / "component3.mp4", "duration": 18.40, "fade_in": True, "fade_out": True},
    {"type": "prof", "start": 129.80, "end": 147.30, "fade_in": True, "fade_out": True},
    {"type": "manim", "clip": RENDERS_DIR / "highlights.mp4", "duration": 14.60, "fade_in": True, "fade_out": True},
    {"type": "prof", "start": 161.90, "end": 174.50, "fade_in": True, "fade_out": True},
    {"type": "manim", "clip": RENDERS_DIR / "contact_cta.mp4", "duration": 16.00, "fade_in": True, "fade_out": True},
    {"type": "prof", "start": 190.50, "end": 199.04, "fade_in": True, "fade_out": False},
]


def build_and_run(mode: str = "preview"):
    if mode == "preview":
        segments = PREVIEW_SEGMENTS
        t_start, t_end = PREVIEW_START, PREVIEW_END
    else:
        segments = FULL_SEGMENTS
        t_start, t_end = FULL_START, FULL_END

    inputs = ["-i", str(SOURCE_VIDEO)]
    manim_input_map = {}
    next_input_idx = 1
    for seg in segments:
        if seg["type"] == "manim":
            clip_str = str(seg["clip"])
            if clip_str not in manim_input_map:
                manim_input_map[clip_str] = next_input_idx
                inputs.extend(["-i", clip_str])
                next_input_idx += 1

    filter_parts = []
    concat_labels = []

    for idx, seg in enumerate(segments):
        lbl = f"v{idx}"
        concat_labels.append(f"[{lbl}]")
        if seg["type"] == "prof":
            dur = round(seg["end"] - seg["start"], 4)
            chain = [
                f"trim=start={seg['start']}:end={seg['end']}",
                "setpts=PTS-STARTPTS",
                "fps=30",
                "scale=1920:1080:force_original_aspect_ratio=decrease",
                "pad=1920:1080:(ow-iw)/2:(oh-ih)/2:black",
                "setsar=1",
                "format=yuv420p",
            ]
            if seg.get("fade_in"):
                chain.append(f"fade=t=in:st=0:d={FADE_DUR}")
            if seg.get("fade_out"):
                st = max(0.0, round(dur - FADE_DUR, 4))
                chain.append(f"fade=t=out:st={st}:d={FADE_DUR}")
            filter_parts.append(f"[0:v]{','.join(chain)}[{lbl}]")
        else:
            in_idx = manim_input_map[str(seg["clip"])]
            dur = seg["duration"]
            chain = [
                f"trim=start=0:end={dur}",
                "setpts=PTS-STARTPTS",
                "fps=30",
                "scale=1920:1080",
                "setsar=1",
                "format=yuv420p",
            ]
            if seg.get("fade_in"):
                chain.append(f"fade=t=in:st=0:d={FADE_DUR}")
            if seg.get("fade_out"):
                st = max(0.0, round(dur - FADE_DUR, 4))
                chain.append(f"fade=t=out:st={st}:d={FADE_DUR}")
            filter_parts.append(f"[{in_idx}:v]{','.join(chain)}[{lbl}]")

    # Concatenate all visual segments in order
    filter_parts.append(f"{''.join(concat_labels)}concat=n={len(segments)}:v=1:a=0[vout]")

    # Continuous uncut audio directly from original video [0:a]
    filter_parts.append(f"[0:a]atrim=start={t_start}:end={t_end},asetpts=PTS-STARTPTS[aout]")

    filter_complex = ";".join(filter_parts)

    cmd = [
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", filter_complex,
        "-map", "[vout]",
        "-map", "[aout]",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        str(OUTPUT_VIDEO),
    ]
    print("Running FFmpeg assembly...")
    subprocess.run(cmd, check=True)
    print(f"Saved assembled video to: {OUTPUT_VIDEO}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["preview", "full"], default="preview")
    args = parser.parse_args()
    build_and_run(args.mode)
