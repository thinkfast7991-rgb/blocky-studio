import asyncio
import edge_tts
import sys

async def main():
    text = open(sys.argv[1], encoding="utf-8").read().strip()
    voice = "en-US-AriaNeural"  # Female narrator voice
    output = sys.argv[2]
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(output)
    print(f"Saved voice-over to {output}")

asyncio.run(main())
