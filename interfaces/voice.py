"""
Voice Interface
===============
Speech-to-text and text-to-speech using FREE libraries:
  - SpeechRecognition (with Google's free Web Speech API via the
    `recognize_google` method -- free, no key for limited use)
  - pyttsx3 for offline, free, cross-platform text-to-speech
  - Alternative free TTS: edge-tts (Microsoft Edge's free neural voices)

This module is optional -- if these libraries aren't installed, AI-OS
still works fully via CLI/GUI/API. Install with:
    pip install SpeechRecognition pyttsx3 pyaudio edge-tts
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.kernel import Kernel

try:
    import speech_recognition as sr
    _SR_AVAILABLE = True
except ImportError:
    _SR_AVAILABLE = False

try:
    import pyttsx3
    _TTS_AVAILABLE = True
except ImportError:
    _TTS_AVAILABLE = False


def speak(text: str):
    if not _TTS_AVAILABLE:
        print(f"[TTS unavailable] ai > {text}")
        return
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()


def listen() -> str:
    if not _SR_AVAILABLE:
        return input("you (typed, mic unavailable)> ")

    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        audio = recognizer.listen(source)
    try:
        return recognizer.recognize_google(audio)
    except sr.UnknownValueError:
        return ""
    except sr.RequestError as e:
        print(f"Speech recognition service error: {e}")
        return ""


def main():
    if not _SR_AVAILABLE or not _TTS_AVAILABLE:
        print(
            "Voice libraries not fully installed. Install with:\n"
            "  pip install SpeechRecognition pyttsx3 pyaudio\n"
            "Falling back to text input/output.\n"
        )

    kernel = Kernel()
    print("AI-OS Voice Interface. Say 'exit' to quit.")
    session_id = "voice-session"

    while True:
        text = listen()
        if not text:
            continue
        print(f"you> {text}")
        if text.lower() in ("exit", "quit"):
            break

        response = kernel.process(text, session_id=session_id)
        print(f"ai > {response}")
        speak(response)

    kernel.shutdown()


if __name__ == "__main__":
    main()
