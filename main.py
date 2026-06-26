#
# NovaAssistant main entry-point
#
# Made by Minkx1
#

import sys

import src.app as app


def main() -> None:
    # WakeWordDetection test
    wwd = app.WakeWordDetection()
    # tts = app.TextToSpeach()
    stt = app.SpeechToText()

    async def handle_conversation():
        # print("[System] How can I help you, sir?")

        timeout = 10.0

        while True:
            command = await stt.listen_command(timeout_seconds=timeout)

            if not command.strip():
                print("[System] Going back to sleep mode.")
                break

            print(f"[User]: {command}")

            quiting_phrases = ["quit", "exit", "stop", "end session"]
            for ph in quiting_phrases:
                if ph in command:
                    sys.exit(0)

            timeout = 10.0

    wwd.main_loop(handle_conversation)


if __name__ == "__main__":
    main()
