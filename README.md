# EE-551-Behind-the-Curtain-Mechatonix-Face



The Behind The Curtain Mechatonix Face is operated by downloading all .py files in this repository, running behind_the_face_gui.py, and speaking into your device's microphone. The graphical user interface presents the user with options to change the mic threshold and silence delay, pause/unpause the program, clear the log of the robot's speech, and reset all settings. Below is a list of the files within this repository and what they do:

    1. robot_voice_v3.py: Records the voice, convert into text string and stores it in list, then again convert text to speech and repeats the sentence in robot voice
    2. face_animation_v2.py: Manages the running of the static and moving face animations.
    3. behind_the_face_main.py: Integrates the speech and face animation functionality so that they work together.
    4. behind_the_face_test.py: Tests functionality of robot_voice_v3.py.
    5. behind_the_face_gui.py: Tkinter control GUI paired with pygame face animation.


And here are instructions for downloading necessary packages that must be downloaded to run this program:
 
    Required models : https://drive.google.com/drive/folders/1DWKz44WSTqU3-xv3Fs1rijJ9dScLzrTB?usp=drive_link
  
    After downloading the files, extract the file, paste the "models" folder in environment folder where python program is saved (please move second inner folder as extraction creates a duplicate folder).
  
    For robot_voice_v3.py:
    1. Must have faster_whisper installed
    2. Must have piper installed
    3. Must have sounddevice installed
    4. Must have numpy installed
    5. Must have pyttsx3 installed
  
    For face_animation_v2.py:
    1. Must have pygame-ce installed


If these instructions are followed then the program should run successfully. The user may need to change the mic threshold and silence delay settings to get the program to work optimally. Low to medium levels is recommended for each of these settings.
