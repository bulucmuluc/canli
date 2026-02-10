import os
import subprocess
from pyrogram import Client, filters
from pyrogram.session import StringSession
from pytgcalls import PyTgCalls
from pytgcalls.types.input_stream import InputStream
from pytgcalls.types.input_stream import InputVideoStream
from pytgcalls.types.input_stream import InputAudioStream
from dotenv import load_dotenv

load_dotenv()

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
SESSION = os.getenv("PYROGRAM_STRING")
CHANNEL_ID = int(os.getenv("TARGET_CHANNEL"))
OWNER_ID = int(os.getenv("OWNER_ID"))

app = Client(
    name="live_userbot",
    api_id=API_ID,
    api_hash=API_HASH,
    session_string=SESSION
)

calls = PyTgCalls(app)

def is_stream_url(text: str) -> bool:
    return any(x in text for x in ("m3u8", "youtube.com", "youtu.be"))

def resolve_stream(url: str) -> str:
    if "m3u8" in url:
        return url
    return subprocess.check_output(
        ["yt-dlp", "-g", url]
    ).decode().strip()

@app.on_message(filters.private & filters.user(OWNER_ID))
async def owner_dm(_, message):
    if not message.text:
        return

    url = message.text.strip()

    if not is_stream_url(url):
        await message.reply("❌ Geçersiz link")
        return

    await message.reply("📡 Canlı yayına aktarılıyor...")

    stream_url = resolve_stream(url)

    await calls.join_group_call(
        CHANNEL_ID,
        InputStream(
            InputVideoStream(stream_url, high_quality=True),
            InputAudioStream(stream_url)
        ),
        stream_type="video"
    )

@app.on_message(filters.private & filters.user(OWNER_ID) & filters.command("stop"))
async def stop_stream(_, message):
    await calls.leave_group_call(CHANNEL_ID)
    await message.reply("⛔ Yayın durduruldu")

@app.on_message(filters.private & filters.user(OWNER_ID) & filters.command("status"))
async def status(_, message):
    if calls.active_calls:
        await message.reply("🔴 Yayın aktif")
    else:
        await message.reply("⚫ Yayın yok")

@app.on_message(filters.command("start"))
async def start(_, message):
    await message.reply("✅ Userbot hazır")

app.start()
calls.start()
print("✅ Pyrogram userbot çalışıyor, owner DM bekleniyor...")
app.idle()
