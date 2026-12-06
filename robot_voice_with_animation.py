# Author 1: Sarang R Sakhare
# Date: 24 Noveber 2026 v1_2
# Description: Records the voice, convert into text string and stores it in list, then again convert text to speechand repeats the sentence in robot voice
# Author 2: Matthew Cruise
# Date: 12/6/2026
# Description: Integrated functionality from face_animation.py to make a static face appear when the program
# is not outputting speech, and make a face with a moving mouth appear when speech is being output.

import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel
from piper import PiperVoice
import face_animation
import time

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
        for event in face_animation.pygame.event.get():
            if event.type == face_animation.pygame.QUIT:
                return None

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
    status = face_animation.static_face_animation()
    if status == "quit":
        return
    try:
        while True:
            sound = listen(mic)
            if sound is None:
                break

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
                duration = len(robot) / rate

                sd.play(robot, rate, blocking=False)
                start_time = time.monotonic()

                while (time.monotonic() - start_time) < duration and sd.get_stream() is not None and sd.get_stream().active:
                    status = face_animation.moving_face_animation()
                    if status == "quit":
                        sd.stop()
                        return

                sd.stop()
                status = face_animation.static_face_animation()
                if status == "quit":
                    break

            # skipping the voice frm microphone when the robot is talking so it doesnt repeat itself
            mic.read(mic.read_available)
    except KeyboardInterrupt:
        pass
    finally:
        sd.stop()
        mic.stop()
        mic.close()
        face_animation.pygame.quit()

if __name__ == "__main__":
        main()