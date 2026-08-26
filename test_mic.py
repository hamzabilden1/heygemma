import sounddevice as sd
import numpy as np

def test_mic():
    print("Testing microphone (3 seconds)... Please speak!")
    try:
        recording = sd.rec(int(3 * 16000), samplerate=16000, channels=1, dtype='int16')
        sd.wait()
        print("Max amplitude:", np.max(np.abs(recording)))
        print("Mean amplitude:", np.mean(np.abs(recording)))
        if np.max(np.abs(recording)) == 0:
            print("ERROR: Microphone is recording absolute SILENCE.")
        else:
            print("Microphone is working and capturing audio.")
    except Exception as e:
        print("Error during recording:", e)

test_mic()
