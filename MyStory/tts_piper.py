# Batch TTS with Piper (MIT, runs locally on Windows, macOS and Linux; each voice is ~60-120 MB and is
# downloaded once from Hugging Face into ~/.cache/family-migration-story/piper-voices).
# usage: python -I tts_piper.py lines.json outdir voice
#   lines.json: [{"base": "intro-1", "text": "...", "speed": 1.0}, ...]
#   voices: en_US-ryan-high (default, male), en_US-lessac-high (female), en_GB-alan-medium, en_US-amy-medium,
#           and voices for ~40 other languages: https://huggingface.co/rhasspy/piper-voices
#   FMS_PIPER_SPEED (default 1.08): >1 is slower, calmer narration.
import json, os, subprocess, sys, time, wave
from pathlib import Path

try:
    from piper_tts import PiperVoice
    from piper_tts.config import SynthesisConfig
    MOD = "piper_tts"
except ImportError:  # piper-tts < 1.9
    from piper import PiperVoice
    from piper.config import SynthesisConfig
    MOD = "piper"

lines = json.load(open(sys.argv[1], encoding="utf-8"))
out, voice = sys.argv[2], sys.argv[3]
vdir = Path.home() / ".cache" / "family-migration-story" / "piper-voices"
model = vdir / f"{voice}.onnx"
if not model.exists():
    vdir.mkdir(parents=True, exist_ok=True)
    print(f"downloading Piper voice {voice} (once)", flush=True)
    subprocess.run([sys.executable, "-m", f"{MOD}.download_voices", voice, "--data-dir", str(vdir)], check=True)
tts = PiperVoice.load(str(model))
base_speed = float(os.environ.get("FMS_PIPER_SPEED", "1.08"))
for L in lines:
    t = time.time()
    cfg = SynthesisConfig(length_scale=base_speed * float(L.get("speed", 1.0)))
    f = os.path.join(out, L["base"] + ".wav")
    with wave.open(f, "wb") as w:
        tts.synthesize_wav(L["text"], w, syn_config=cfg)
    with wave.open(f, "rb") as w:
        secs = w.getnframes() / w.getframerate()
    print(f'{L["base"]}\t{secs:.2f}s\t({time.time() - t:.1f}s)', flush=True)
