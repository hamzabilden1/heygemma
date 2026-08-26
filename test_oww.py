import sounddevice as sd
import numpy as np
from openwakeword.model import Model
import time

print("Loading model...")
model = Model(wakeword_models=["hey_jarvis"], inference_framework="onnx")

print("Listening for 'Hey Jarvis'...")

def test():
    CHUNK_SIZE = 1280
    with sd.InputStream(samplerate=16000, channels=1, blocksize=CHUNK_SIZE, dtype=np.int16) as stream:
        for _ in range(100):  # 100 * 80ms = 8 seconds
            chunk, overflowed = stream.read(CHUNK_SIZE)
            predictions = model.predict(chunk.flatten())
            
            # predictions looks like {"hey_jarvis": 0.123}
            score = list(predictions.values())[0] if predictions else 0
            if score > 0.05:
                print(f"Score: {score:.3f}")
            if score > 0.3:
                print(f"*** WAKE WORD DETECTED! Score: {score:.3f} ***")
                break
                
test()
