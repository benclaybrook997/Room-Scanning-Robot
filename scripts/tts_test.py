import sys
from speech import speak

speak(" ".join(sys.argv[1:]) or "Hello. I am your room scanning robot. I can see three people.")
