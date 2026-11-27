import io
import math
import struct
import wave
from pathlib import Path

def create_sample_wav():
    path = Path("tests/sample_bn.wav")
    path.parent.mkdir(parents=True, exist_ok=True)
    sample_rate = 16000
    duration_s = 3.0
    num_samples = int(sample_rate * duration_s)

    with wave.open(str(path), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        samples = bytearray()
        for i in range(num_samples):
            t = i / sample_rate
            val = 0.3 * math.sin(2 * math.pi * 300.0 * t)
            sample_val = int(val * 32767)
            samples.extend(struct.pack("<h", sample_val))
        wav_file.writeframes(samples)
    print("Created", path, f"({path.stat().st_size} bytes)")

if __name__ == "__main__":
    create_sample_wav()
