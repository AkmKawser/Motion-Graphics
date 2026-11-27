import argparse
import subprocess
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
MANIM_DIR = Path(__file__).resolve().parent
RENDERS_DIR = MANIM_DIR / "renders"
ASSETS_DIR = MANIM_DIR / "assets"
LOGO_PNG = ASSETS_DIR / "nia_logo_transparent.png"
SOURCE_VIDEO = ROOT_DIR / "Projects" / "Project-1" / "Videos" / "video-1.mp4"
OUTPUT_VIDEO = ROOT_DIR / "Projects" / "Project-1" / "Videos" / "video-1-animated.mp4"

# Black-glass frosted overlay parameters:
# - Transition duration: 0.50s smooth ramp in and 0.50s smooth ramp out
# - Isotropic extreme blur: gblur sigma=90 + sigmaV=90 (3 passes) so no horizontal/vertical streaks
#   or recognizable facial features remain — only soft, diffused ambient light behind smoked black glass
# - Dark smoked-glass tint & slight desaturation so the background looks like dark frosted obsidian glass
# - Transparent NIA logo embedded inside the frosted black glass backdrop (centered emblem watermark),
#   smoothly fading in and out with the 0.50s glass transition
GLASS_FADE_DUR = 0.50
MAX_BLUR_SIGMA = 90.0
GLASS_BRIGHTNESS = -0.45
GLASS_CONTRAST = 0.42
GLASS_SATURATION = 0.55
LOGO_GLASS_OPACITY = 0.22

# Preview window: 65.00s -> 105.00s (40.00s duration)
# Demonstrates two full professor -> frosted black glass (with NIA logo) + Manim overlay -> professor cycles:
# 1) 65.00 - 69.50 (4.50s): Professor normal sharp video
# 2) 69.50 - 86.60 (17.10s): Frosted black glass + NIA transparent logo + Manim Cutaway 1
# 3) 86.60 - 89.50 (2.90s): Professor normal sharp video ("Secondly...")
# 4) 89.50 - 101.60 (12.10s): Frosted black glass + NIA transparent logo + Manim Cutaway 2
# 5) 101.60 - 105.00 (3.40s): Professor normal sharp video ("Thirdly...")
PREVIEW_START = 65.00
PREVIEW_END = 105.00
PREVIEW_SEGMENTS = [
    {"type": "prof", "start": 65.00, "end": 69.50},
    {"type": "manim", "start": 69.50, "end": 86.60, "clip": RENDERS_DIR / "component1.mov", "duration": 17.10},
    {"type": "prof", "start": 86.60, "end": 89.50},
    {"type": "manim", "start": 89.50, "end": 101.60, "clip": RENDERS_DIR / "component2.mov", "duration": 12.10},
    {"type": "prof", "start": 101.60, "end": 105.00},
]

# Full video timeline: 0.00s -> 199.04s (all 5 key-point cutaways)
FULL_START = 0.00
FULL_END = 199.04
FULL_SEGMENTS = [
    {"type": "prof", "start": 0.00, "end": 69.50},
    {"type": "manim", "start": 69.50, "end": 86.60, "clip": RENDERS_DIR / "component1.mov", "duration": 17.10},
    {"type": "prof", "start": 86.60, "end": 89.50},
    {"type": "manim", "start": 89.50, "end": 101.60, "clip": RENDERS_DIR / "component2.mov", "duration": 12.10},
    {"type": "prof", "start": 101.60, "end": 111.40},
    {"type": "manim", "start": 111.40, "end": 129.80, "clip": RENDERS_DIR / "component3.mov", "duration": 18.40},
    {"type": "prof", "start": 129.80, "end": 147.30},
    {"type": "manim", "start": 147.30, "end": 161.90, "clip": RENDERS_DIR / "highlights.mov", "duration": 14.60},
    {"type": "prof", "start": 161.90, "end": 174.50},
    {"type": "manim", "start": 174.50, "end": 190.50, "clip": RENDERS_DIR / "contact_cta.mov", "duration": 16.00},
    {"type": "prof", "start": 190.50, "end": 199.04},
]


def build_and_run(mode: str = "preview"):
    if mode == "preview":
        segments = PREVIEW_SEGMENTS
        t_start, t_end = PREVIEW_START, PREVIEW_END
    else:
        segments = FULL_SEGMENTS
        t_start, t_end = FULL_START, FULL_END

    # Input 0: source professor video
    # Input 1: transparent NIA logo PNG (looped static image)
    inputs = [
        "-i", str(SOURCE_VIDEO),
        "-loop", "1", "-framerate", "30", "-i", str(LOGO_PNG),
    ]
    logo_input_idx = 1
    manim_input_map = {}
    next_input_idx = 2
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
            chain = [
                f"trim=start={seg['start']}:end={seg['end']}",
                "setpts=PTS-STARTPTS",
                "fps=30",
                "scale=1920:1080:force_original_aspect_ratio=decrease",
                "pad=1920:1080:(ow-iw)/2:(oh-ih)/2:black",
                "setsar=1",
                "format=yuv420p",
            ]
            filter_parts.append(f"[0:v]{','.join(chain)}[{lbl}]")
        else:
            in_idx = manim_input_map[str(seg["clip"])]
            dur = round(seg["end"] - seg["start"], 4)
            fade = GLASS_FADE_DUR
            fade_out_start = round(dur - fade, 4)
            sigma = MAX_BLUR_SIGMA
            b_val = GLASS_BRIGHTNESS
            c_drop = round(1.0 - GLASS_CONTRAST, 4)
            c_hold = GLASS_CONTRAST
            s_drop = round(1.0 - GLASS_SATURATION, 4)
            s_hold = GLASS_SATURATION

            # Explicit filter ID for this key-point segment's gblur instance.
            # Set both sigma (horizontal) AND sigmaV (vertical) dynamically so the blur
            # is completely isotropic (round frosted black glass).
            gb_id = f"gb{idx}"
            sendcmd_glass = (
                f"0.0-{fade} [expr] gblur@{gb_id} sigma ({sigma}*TI); "
                f"0.0-{fade} [expr] gblur@{gb_id} sigmaV ({sigma}*TI); "
                f"{fade}-{fade_out_start} [enter] gblur@{gb_id} sigma {sigma}; "
                f"{fade}-{fade_out_start} [enter] gblur@{gb_id} sigmaV {sigma}; "
                f"{fade_out_start}-{dur} [expr] gblur@{gb_id} sigma ({sigma}*(1-TI)); "
                f"{fade_out_start}-{dur} [expr] gblur@{gb_id} sigmaV ({sigma}*(1-TI));"
            )

            # Smoothly ramp into the dark smoked-glass tint over 0.5s and back out over 0.5s
            b_expr = (
                f"if(lt(t\\,{fade})\\,{b_val}*(t/{fade})\\,"
                f"if(gt(t\\,{fade_out_start})\\,{b_val}*((({dur}-t)/{fade}))\\,{b_val}))"
            )
            c_expr = (
                f"if(lt(t\\,{fade})\\,1-{c_drop}*(t/{fade})\\,"
                f"if(gt(t\\,{fade_out_start})\\,1-{c_drop}*((({dur}-t)/{fade}))\\,{c_hold}))"
            )
            s_expr = (
                f"if(lt(t\\,{fade})\\,1-{s_drop}*(t/{fade})\\,"
                f"if(gt(t\\,{fade_out_start})\\,1-{s_drop}*((({dur}-t)/{fade}))\\,{s_hold}))"
            )

            amb_lbl = f"amb{idx}"
            cnt_lbl = f"cnt{idx}"
            comp_lbl = f"comp{idx}"
            glass_lbl = f"glass{idx}"
            logo_lbl = f"logo{idx}"
            glass_logo_lbl = f"glogo{idx}"
            fg_lbl = f"fg{idx}"

            # 1) Unified 1920x1080 base canvas BEFORE blurring so there are no vertical seam edges
            amb_chain = [
                f"trim=start={seg['start']}:end={seg['end']}",
                "setpts=PTS-STARTPTS",
                "fps=30",
                "scale=1920:1080:force_original_aspect_ratio=increase",
                "crop=1920:1080",
                "setsar=1",
                "format=yuv420p",
                f"fade=t=in:st=0:d={fade}",
                f"fade=t=out:st={fade_out_start}:d={fade}",
            ]
            cnt_chain = [
                f"trim=start={seg['start']}:end={seg['end']}",
                "setpts=PTS-STARTPTS",
                "fps=30",
                "scale=1920:1080:force_original_aspect_ratio=decrease",
                "setsar=1",
                "format=yuv420p",
            ]

            # 2) Apply uniform 2D frosted glass blur (sigma + sigmaV = 90) and dark smoked-glass tint
            glass_chain = [
                f"sendcmd=c='{sendcmd_glass}'",
                f"gblur@{gb_id}=sigma=0:sigmaV=0:steps=3",
                f"eq=eval=frame:brightness='{b_expr}':contrast='{c_expr}':saturation='{s_expr}'",
            ]

            # 3) Transparent NIA logo embedded inside the frosted black glass backdrop
            #    Scaled to 560px height, centered in the black glass layer with subtle glass-etched opacity,
            #    fading in and out smoothly with the 0.5s black-glass transition
            logo_chain = [
                f"trim=start=0:end={dur}",
                "setpts=PTS-STARTPTS",
                "fps=30",
                "scale=-1:560",
                "format=rgba",
                f"colorchannelmixer=aa={LOGO_GLASS_OPACITY}",
                f"fade=t=in:st=0:d={fade}:alpha=1",
                f"fade=t=out:st={fade_out_start}:d={fade}:alpha=1",
            ]

            # 4) Transparent Manim 3Blue1Brown foreground layer
            fg_chain = [
                f"trim=start=0:end={dur}",
                "setpts=PTS-STARTPTS",
                "fps=30",
                "scale=1920:1080",
                "setsar=1",
                "format=yuva444p10le",
            ]

            filter_parts.append(f"[0:v]{','.join(amb_chain)}[{amb_lbl}]")
            filter_parts.append(f"[0:v]{','.join(cnt_chain)}[{cnt_lbl}]")
            filter_parts.append(f"[{amb_lbl}][{cnt_lbl}]overlay=(W-w)/2:(H-h)/2,format=yuv420p[{comp_lbl}]")
            filter_parts.append(f"[{comp_lbl}]{','.join(glass_chain)}[{glass_lbl}]")
            filter_parts.append(f"[{logo_input_idx}:v]{','.join(logo_chain)}[{logo_lbl}]")
            filter_parts.append(
                f"[{glass_lbl}][{logo_lbl}]overlay=(W-w)/2:(H-h)/2:format=auto[{glass_logo_lbl}]"
            )
            filter_parts.append(f"[{in_idx}:v]{','.join(fg_chain)}[{fg_lbl}]")
            filter_parts.append(
                f"[{glass_logo_lbl}][{fg_lbl}]overlay=0:0:format=auto,format=yuv420p[{lbl}]"
            )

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
