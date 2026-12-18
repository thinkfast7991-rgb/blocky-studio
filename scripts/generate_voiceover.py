import asyncio
import edge_tts

TEXT = """In this world, reading is against the law. You see, books are forbidden and the school buildings stand empty. You see, the mayor enforces the ban with police and the town watches. Anyone caught reading loses a week of meals. No one knows why. My grandfather keeps an old blue backpack on top of his wardrobe. He never opens it. He just dusts it once a week. My name is Pip. I am the kid who likes to learn. I read cereal boxes at breakfast. I read jam-jar labels at lunch. I read medicine-bottle backs at dinner. I read anything I can find in the house. The other kids call me page-turner. They mock me every single day. And I do not care. I wear the name anyway. And I read under the blankets with a torch. Then came the day they brought the diggers to the last school in town. They would pull it down, brick by brick, until nothing was left but a pile of stones. The mayor tried to stop them. He failed. The police chief tried to stop them. He failed. The builder tried to start the digger. It would not start. The engineer tried to start the digger. It would not start either. The fire chief tried to stop them. He failed. The school head tried to stop them. He failed. The town elder tried to stop them. He failed. The priest tried to stop them. He failed. That is when I understood. Grandma always says one thing: "A mind that reads is a mind that is free." The school was never the danger. Keeping us from learning was the danger all along. I climbed the fence with the blue backpack on my back. My heart thudded against my ribs. The doors were locked. I kicked them open. I found the key under a stone. I unlocked the front gate. I walked down the empty hall. I climbed the stairs to the library. I reached the top shelf. I ran inside past the empty desks. I grabbed the books from the shelves. One small gesture: I handed a book to a child standing in the street. The child opened it at once. Now learning is legal again. Now every child reads under the same light. Now the diggers sleep. Nobody called me page-turner again."""

OUTPUT = "projects/school-is-illegal/audio/narration.wav"


async def main():
    communicate = edge_tts.Communicate(TEXT, voice="en-US-GuyNeural", rate="+10%")
    await communicate.save(OUTPUT)


if __name__ == "__main__":
    asyncio.run(main())