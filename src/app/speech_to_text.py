#
# This module contains Speech-to-Text functionality using Vosk API
#
# Made by Minkx1
#

import asyncio
import json
import os

import pyaudio
from vosk import KaldiRecognizer, Model


class SpeechToText:
    PATH: str = "data/models/Vosk/vosk-model-small-en-us-0.15"

    def __init__(self) -> None:
        print("[STT] Loading Vosk model into memory...")
        if not os.path.exists(SpeechToText.PATH):
            raise FileNotFoundError(
                f"[STT] Vosk model not found at {SpeechToText.PATH}"
            )

        self.model = Model(SpeechToText.PATH)
        self.sample_rate = 16000
        self.pyaudio_instance = pyaudio.PyAudio()

    async def listen_command(self, timeout_seconds: float = 10.0) -> str:
        """
        Opens the microphone for timeout_seconds.
        Listens to the stream and returns the recognized text once the user is silent.
        """
        recognizer = KaldiRecognizer(self.model, self.sample_rate)

        stream = self.pyaudio_instance.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=4000,  # ~250 ms audio chunks
        )
        stream.start_stream()

        print(
            f"[STT] Microphone active. Watching for command (Timeout: {timeout_seconds}s)..."
        )

        start_time = asyncio.get_event_loop().time()
        command_text = ""

        try:
            while True:
                # Checking for timeout
                current_time = asyncio.get_event_loop().time()
                if (current_time - start_time) > timeout_seconds:
                    print("[STT] Session timed out (Silence).")
                    break

                if stream.get_read_available() > 0:
                    # chunk size 4000 frames
                    data = stream.read(4000, exception_on_overflow=False)

                    # Згодовуємо порцію у Vosk
                    if recognizer.AcceptWaveform(data):
                        # Pause in speech
                        result: dict[str, str] = json.loads(recognizer.Result())
                        command_text = result.get("text", "")
                        if command_text.strip():
                            break
                    else:
                        # partial_result = json.loads(recognizer.PartialResult())
                        pass

                # Мікро-пауза, щоб не забивати ядро процесора в zero-loop циклі
                await asyncio.sleep(0.01)

        finally:
            # Гарантовано чистим за собою мікрофон
            stream.stop_stream()
            stream.close()

        return command_text
