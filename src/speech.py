import os, subprocess, wave
import numpy as np
os.environ.setdefault("XDG_RUNTIME_DIR", "/run/user/%d" % os.getuid())

VOICE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voices")
VOICE = "en_US-lessac-medium"
_model = None
_voice = None

# ---------- Devices ----------
def find_mic(hint="C270"):
    """Find the webcam mic's name in the sound server."""
    out = subprocess.run(["pactl", "list", "short", "sources"],
                         capture_output=True, text=True, check=True).stdout
    names = [l.split("\t")[1] for l in out.splitlines() if len(l.split("\t")) > 1]
    names = [n for n in names if not n.endswith(".monitor")]
    for n in names:
        if hint.lower() in n.lower():
            return n
    for n in names:
        if "usb" in n.lower():
            return n
    raise RuntimeError(f"No mic matching '{hint}'. Inputs seen: {names or 'none'}")

def find_speaker(hint="bluez"):
    """Return the Bluetooth speaker's sink name, or None to use the default output."""
    out = subprocess.run(["pactl", "list", "short", "sinks"],
                         capture_output=True, text=True, check=True).stdout
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) > 1 and hint.lower() in parts[1].lower():
            return parts[1]
    return None

# ---------- Listening ----------
def record_wav(path="question.wav", seconds=5, source=None):
    """Record from the webcam mic (16 kHz mono) for a fixed number of seconds."""
    source = source or find_mic()
    subprocess.run(["timeout", str(seconds), "parecord", f"--device={source}",
                    "--rate=16000", "--channels=1", "--format=s16le",
                    "--file-format=wav", path])
    return path

def record_until_silence(path="question.wav", max_seconds=10, silence_seconds=1.0, source=None):
    """Record until you stop talking (or max_seconds)."""
    rate, step = 16000, 0.1
    n = int(rate * step) * 2                        # bytes in 100 ms of 16-bit mono audio
    proc = subprocess.Popen(mic_cmd(source), stdout=subprocess.PIPE)
    chunks, floor, spoke, quiet = [], None, False, 0.0
    try:
        while len(chunks) * step < max_seconds:
            data = proc.stdout.read(n)
            if len(data) < n:
                break
            chunks.append(data)
            level = np.abs(np.frombuffer(data, dtype=np.int16)).mean()
            floor = level if floor is None else min(floor, level)   # quietest moment = background noise
            if level > max(floor * 4, 250):                         # clearly louder than the background
                spoke, quiet = True, 0.0
            elif spoke:
                quiet += step
                if quiet >= silence_seconds:                        # quiet long enough after speech: done
                    break
    finally:
        proc.terminate()
        proc.wait()
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(b"".join(chunks))
    return path

# ---------- Speech to text ----------
def read_wav(path):
    with wave.open(path) as w:
        raw = w.readframes(w.getnframes())
    if not raw:                                    # header wasn't finalized
        raw = open(path, "rb").read()[44:]
    return np.frombuffer(raw, dtype=np.int16)

def get_model(name="base.en"):
    global _model
    if _model is None:
        import torch, whisper
        device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Loading Whisper '{name}' on {device}...")
        _model = whisper.load_model(name, device=device)
    return _model

def transcribe(path, model_name="base.en", prompt="How many people are in the room?"):
    """Return the text of a 16 kHz mono wav. Returns '' if the recording is nearly silent."""
    pcm = read_wav(path)
    if len(pcm) < 8000 or np.abs(pcm).max() < 500:   # under 0.5 s, or almost no sound
        return ""
    audio = pcm.astype(np.float32) / 32768.0
    model = get_model(model_name)
    r = model.transcribe(audio, language="en",
                         fp16=(model.device.type == "cuda"),
                         initial_prompt=prompt)
    return r["text"].strip()

# ---------- Text to speech ----------
def synth_wav(text, path="answer.wav", voice=VOICE):
    """Synthesize with the voice kept loaded in memory (fast after the first call)."""
    global _voice
    if _voice is None:
        from piper import PiperVoice
        _voice = PiperVoice.load(os.path.join(VOICE_DIR, voice + ".onnx"))
    with wave.open(path, "wb") as wav_file:
        _voice.synthesize_wav(text, wav_file)
    return path

def play_wav(path, lead_in=0.4):
    """Play a wav on the Bluetooth speaker (or the default output). A short silent
    lead-in gives the speaker time to wake up so it doesn't clip the first word."""
    with wave.open(path) as w:
        params, raw = w.getparams(), w.readframes(w.getnframes())
    pad = b"\x00" * int(params.framerate * lead_in) * params.sampwidth * params.nchannels
    padded = path.replace(".wav", "_padded.wav")
    with wave.open(padded, "wb") as w:
        w.setparams(params)
        w.writeframes(pad + raw)
    sink = find_speaker()
    subprocess.run(["paplay"] + ([f"--device={sink}"] if sink else []) + [padded])

def speak(text, voice=VOICE):
    play_wav(synth_wav(text, "answer.wav", voice))


def mic_cmd(source=None):
    """Command that streams raw 16 kHz mono audio from the mic to stdout."""
    try:
        source = source or find_mic()
        return ["parecord", f"--device={source}", "--rate=16000",
                "--channels=1", "--format=s16le", "--raw"]
    except Exception:
        # the sound server can't see the mic: record straight from the USB device through ALSA
        return ["arecord", "-D", "plughw:CARD=WEBCAM,DEV=0", "-f", "S16_LE",
                "-r", "16000", "-c", "1", "-t", "raw", "-q", "-"]

def find_speaker(hints=("usb", "bluez")):
    """Prefer a USB speaker, then a Bluetooth one; None means use the default output."""
    out = subprocess.run(["pactl", "list", "short", "sinks"],
                         capture_output=True, text=True, check=True).stdout
    names = [l.split("\t")[1] for l in out.splitlines() if len(l.split("\t")) > 1]
    for h in hints:
        for n in names:
            if h in n.lower():
                return n
    return None
