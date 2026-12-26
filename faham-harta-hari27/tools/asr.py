import sys, json
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
import subprocess, numpy as np
raw = subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout
audio = np.frombuffer(raw, dtype=np.float32)
segs, info = m.transcribe(audio, language="ms", word_timestamps=True, beam_size=5)
out = []
for s in segs:
    for w in s.words: out.append([round(w.start,2), round(w.end,2), w.word.strip()])
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False)
print(" ".join(f"{w[2]}@{w[0]}" for w in out))
