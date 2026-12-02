# Author: Sarang R Sakhare
# Date: 24 Noveber 2026 v1_2
# Description: Records the voice, convert into text string and stores it in list, then again convert text to speechand repeats the sentence in robot voice 

import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel
from piper import PiperVoice

threshold = 0.02   # mic sensitivity
delay = 25         # small delay to avoid output voice talking too soon
voice_tune = 50    # frequency of the output voice

# Loading the models
whisper = WhisperModel("models/whisper-small.en", device="cpu", compute_type="int8", cpu_threads=6)
voice = PiperVoice.load("models/piper/en_US-ryan-medium.onnx")
rate = voice.config.sample_rate       # sample rate of the recording voice


# Recording the voice from the microphone
def listen(mic):
    sound = []
    quiet = 0
    talking = False

    while not talking or quiet < delay:
        data, _ = mic.read(512)                     # needs two variables because of the mic.read_available
        chunk = data[:, 0]

        if np.abs(chunk).mean() > threshold:
            talking = True
            quiet = 0

        else:
            quiet += 1

        # record only once you have started talking
        if talking:
            sound.extend(chunk)
    return np.array(sound, np.float32)


# Accesing the Microphone
mic = sd.InputStream(samplerate=16000, channels=1, blocksize=512, dtype="float32")
mic.start()


def main():
    while True:
        sound = listen(mic)

        # converting speech to text
        segments, _ = whisper.transcribe(sound, language="en", beam_size=1)          # needs two variables because transcribe function gives two parameters
        text = ""

        for segment in segments:
            text = text + segment.text        #segment.text gives the words said by the user in each segment decoded by whisper

        if text:
            print("text:" + text)

            # converting text to speech
            pieces = []
            tu = voice.synthesize(text)
        
            for piece in tu:
                pieces.extend(piece.audio_float_array)

            robot = np.array(pieces, "float32")
            robot = np.append(robot, np.zeros(rate // 2))       # adding small delay to not skip last words spoke
            sd.play(robot, rate, blocking=True)

        # skipping the voice frm microphone when the robot is talking so it doesnt repeat itself
        mic.read(mic.read_available)

if __name__ == "__main__":
    main()


