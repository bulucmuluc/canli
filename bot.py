import os
import asyncio
import subprocess
from telethon import TelegramClient, events
from telethon.sessions import StringSession
from pytgcalls import PyTgCalls
from pytgcalls.types.input_stream import InputStream
from pytgcalls.types.input_stream import InputVideoStream
from pytgcalls.types.input_stream import InputAudioStream
from dotenv import load_dotenv

load_dotenv()

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
SESSION = os.getenv("STRING_SESSION")
CHANNEL_ID = int(os.getenv("TARGET_CHANNEL"))
OWNER_ID = int(os.getenv("OWNER_ID"))

client = TelegramClient(StringSession(SESSION), API_ID, API_HASH)
calls = PyTgCalls(client)

def is_stream_url(text: str):
    return "m3u8" in text or "youtube.com" in text or "youtu.be" in text

def resolve_stream(url: str):
    if "m3u8" in url:
        return url
    return subprocess.check_output(["yt-dlp", "-g", url]).decode().strip()

@client.on(events.NewMessage(from_users=OWNER_ID))
async def owner_handler(event):
    if not event.text:
        return

    text = event.text.strip()

    if not is_stream_url(text):
        await event.reply("❌ Geçersiz link")
        return

    await event.reply("📡 Canlı yayına aktarılıyor...")

    stream_url = resolve_stream(text)

    await calls.join_group_call(
        CHANNEL_ID,
        InputStream(
            InputVideoStream(stream_url, high_quality=True),
            InputAudioStream(stream_url)
        ),
        stream_type="video"
    )

async def main():
    await client.start()
    await calls.start()
    print("✅ Userbot hazır. Owner DM bekleniyor...")
    await asyncio.Future()

asyncio.run(main())
