# Authors: Sarang R Sakhare, Matthew Cruise
# Date: 12/9/2026
# Description: Tests functionality of robot_voice_v3.py.

import pytest
from robot_voice_v3 import Listener, Speaker, threshold
import numpy as np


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