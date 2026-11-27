import json
import subprocess
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel

VIDEO_PATH = Path(__file__).resolve().parent.parent / "Projects" / "Project-1" / "Videos" / "video-1.mp4"
OUT_PATH = Path(__file__).resolve().parent / "transcript_timestamps.json"

def load_audio_ffmpeg(path: Path, sr: int = 16000) -> np.ndarray:
    cmd = [
        "ffmpeg", "-nostdin", "-threads", "0",
        "-i", str(path),
        "-f", "s16le", "-ac", "1", "-acodec", "pcm_s16le", "-ar", str(sr), "-"
    ]
    out = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(out, np.int16).flatten().astype(np.float32) / 32768.0

def main():
    audio = load_audio_ffmpeg(VIDEO_PATH, 16000)
    model = WhisperModel("base.en", device="cpu", compute_type="int8")
    segments, info = model.transcribe(audio, word_timestamps=True)
    result = []
    for seg in segments:
        words = [
            {"word": w.word, "start": round(w.start, 2), "end": round(w.end, 2)}
            for w in (seg.words or [])
        ]
        result.append({
            "id": seg.id,
            "start": round(seg.start, 2),
            "end": round(seg.end, 2),
            "text": seg.text.strip(),
            "words": words,
        })
        print(f"[{seg.start:06.2f} -> {seg.end:06.2f}] {seg.text.strip()}")
    OUT_PATH.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"\nSaved transcript to {OUT_PATH}")

if __name__ == "__main__":
    main()
