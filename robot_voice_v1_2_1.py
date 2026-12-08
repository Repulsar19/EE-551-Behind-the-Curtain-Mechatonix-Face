# Author: Sarang R Sakhare
# Date: 8 December 2026 v1_2_1
# Description: Records the voice, convert into text string and stores it in list, then again convert text to speech and repeats the sentence in robot voice

import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel
from piper import PiperVoice

threshold = 0.02   # mic sensitivity
delay = 25         # small delay to avoid output voice talking too soon
voice_tune = 50    # frequency of the output voice


# Handles recording voice from the microphone
class Listener:
    def __init__(self, threshold, delay):
        self.threshold = threshold      # mic sensitivity
        self.delay = delay              # small delay to avoid output voice talking too soon
        self.mic = None                 # holds microphone stream

    # Accessing the Microphone
    def start_mic(self):
        self.mic = sd.InputStream(samplerate=16000, channels=1, blocksize=512, dtype="float32")
        self.mic.start()

    # Recording the voice from the microphone
    def listen(self):
        sound = []          # list to store sound chunks
        quiet = 0           # counts quiet frames
        talking = False     # tracks if user started talking

        while not talking or quiet < self.delay:
            data, _ = self.mic.read(512)    # needs two variables because of the mic.read_available
            chunk = data[:, 0]

            if np.abs(chunk).mean() > self.threshold:
                talking = True
                quiet = 0
            else:
                quiet += 1

            # record only once you have started talking
            if talking:
                sound.extend(chunk)

        return np.array(sound, np.float32)

    # Skipping the voice from microphone when the robot is talking so it doesnt repeat itself
    def skip_mic(self):
        self.mic.read(self.mic.read_available)


# Handles speech to text and text to speech
class Speaker:
    def __init__(self, voice_tune):
        self.voice_tune = voice_tune    # frequency of the output voice
        self.whisper = None             # holds whisper model
        self.voice = None               # holds piper voice model
        self.rate = 22050               # sample rate of the recording voice

    # Loading the models
    def load_models(self):
        self.whisper = WhisperModel("models/whisper-small.en", device="cpu", compute_type="int8", cpu_threads=6)
        self.voice = PiperVoice.load("models/piper/en_US-ryan-medium.onnx")
        self.rate = self.voice.config.sample_rate

    # Converting speech to text
    def get_text(self, sound):
        segments, _ = self.whisper.transcribe(sound, language="en", beam_size=1)    # needs two variables because transcribe function gives two parameters
        text = ""   # string to store spoken words

        for segment in segments:
            text = text + segment.text  # segment.text gives the words said by the user in each segment decoded by whisper

        return text

    # Converting text to speech and playing it
    def speak(self, text):
        pieces = []                         # list to store audio pieces
        tu = self.voice.synthesize(text)    # creates voice pieces

        for piece in tu:
            pieces.extend(piece.audio_float_array)

        robot = np.array(pieces, "float32")
        robot = np.append(robot, np.zeros(self.rate // 2))  # adding small delay to not skip last words spoke
        sd.play(robot, self.rate, blocking=True)
        return robot


def main():
    # Create objects from the two classes
    my_listener = Listener(threshold, delay)
    my_listener.start_mic()

    my_speaker = Speaker(voice_tune)
    my_speaker.load_models()

    while True:
        sound = my_listener.listen()
        text = my_speaker.get_text(sound)

        if text:
            print("text:" + text)
            my_speaker.speak(text)

        # skipping the voice frm microphone when the robot is talking so it doesnt repeat itself
        my_listener.skip_mic()



def test_listener_values():
    # Tp check if Listener saves threshold and delay properly
    obj = Listener(0.02, 25)
    assert obj.threshold == 0.02
    assert obj.delay == 25


def test_speaker_values():
    # To check if Speaker saves voice_tune and default rate properly
    obj = Speaker(50)
    assert obj.voice_tune == 50
    assert obj.rate == 22050


def test_quiet_vs_loud_chunk():
    # To check if volume math detects loud vs quiet sound chunks
    quiet_chunk = np.zeros(512, dtype=np.float32)
    loud_chunk = np.ones(512, dtype=np.float32) * 0.1

    assert np.abs(quiet_chunk).mean() < threshold
    assert np.abs(loud_chunk).mean() > threshold


def test_text_combining():
    # To check if segment text strings combine properly
    words = ["Hello", " robot", " friend"]
    text = ""
    for w in words:
        text = text + w

    assert text == "Hello robot friend"


def test_silence_delay_padding():
    # To check if half-second silence zeros are appended properly
    rate = 16000
    robot = np.array([0.1, 0.2, 0.3], dtype="float32")
    robot = np.append(robot, np.zeros(rate // 2))

    # 3 audio numbers + 8000 zeros = 8003 total length
    assert len(robot) == 8003


if __name__ == "__main__":
    main()
