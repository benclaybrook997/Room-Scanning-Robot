import time
from speech import record_until_silence, transcribe, get_model, synth_wav, play_wav

t = time.time(); get_model(); print(f"Whisper loaded in {time.time()-t:.1f} s")
t = time.time(); synth_wav("Ready.", "warmup.wav"); print(f"Voice loaded in {time.time()-t:.1f} s")
transcribe("mic_test.wav")                    # one throwaway run to warm up the GPU

while True:
    if input("\nPress Enter and ask a question (q to quit)... ").strip().lower() == "q":
        break
    t0 = time.time()
    path = record_until_silence();                              t1 = time.time()
    text = transcribe(path);                                    t2 = time.time()
    print("Heard:", repr(text))
    reply = f"I heard: {text}" if text else "Sorry, I did not catch that."
    wav = synth_wav(reply, "answer.wav");                       t3 = time.time()
    play_wav(wav);                                              t4 = time.time()
    print(f"listen {t1-t0:.1f}s | transcribe {t2-t1:.1f}s | synth {t3-t2:.1f}s | "
          f"playback {t4-t3:.1f}s | wait after you stop: {t3-t1:.1f}s")
