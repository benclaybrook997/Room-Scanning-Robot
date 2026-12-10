import sys, time
from speech import record_wav, transcribe

if len(sys.argv) > 1 and sys.argv[1] != "--live":
    path = sys.argv[1]
else:
    print("Speak after the prompt. Recording 5 s...")
    input("Press Enter to start recording...")
    path = record_wav("question.wav", seconds=5)

t0 = time.time()
text = transcribe(path)
print(f"\nHeard: {text!r}")
print(f"Took {time.time() - t0:.1f} s (includes model load on the first run)")
