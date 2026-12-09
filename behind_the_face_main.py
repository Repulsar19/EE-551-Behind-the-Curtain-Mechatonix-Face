# Author: Sarang R Sakhare, Matthew Cruise
# Date: 12/9/2026
# Description: Integrates the speech and face animation functionality so that they work together.

from robot_voice_v3 import Listener, Speaker, threshold, delay, voice_tune
from face_animation_v2 import Face, canvas, frame_clock, fps, min_mouth_state, moving_mouth_state, direction, mouth_open_min, mouth_open_max, speed
import pygame
import threading

def main():
    # Create objects from the three classes
    my_listener = Listener(threshold, delay)
    my_listener.start_mic()

    my_speaker = Speaker(voice_tune)
    my_speaker.load_models()

    my_face = Face(canvas, frame_clock, fps, min_mouth_state, moving_mouth_state, direction, mouth_open_min, mouth_open_max, speed)

    running = True
    while running:
        # Starts with static face
        status = my_face.static_face_animation()
        if status == "quit":
            running = False
            break

        # Listens for speech and converts speech to text
        sound = my_listener.listen()
        text = my_speaker.get_text(sound)

        if text:
            # Prints text
            print("text:" + text)

            # Creates and starts separate speech thread so the speech and animation can run simultaneously
            speech_thread = threading.Thread(target=my_speaker.speak, args=(text,), daemon=True)
            speech_thread.start()

            # Checks if speech is being output on the speech thread and if so runs the moving face animation
            while speech_thread.is_alive():
                step_status = my_face.moving_face_step()
                if step_status == "quit":
                    running = False
                    break

            # Ends speech thread
            speech_thread.join()

            # Returns to static face
            my_face.static_face_animation()

        # skipping the voice frm microphone when the robot is talking so it doesn't repeat itself
        my_listener.skip_mic()

if __name__ == "__main__":
    main()
