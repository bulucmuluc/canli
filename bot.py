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
    StringSession(SESSION),
    api_id=API_ID,
    api_hash=API_HASH
)

calls = PyTgCalls(app)

def is_stream_url(text):
    if not text:
        return False
    return "m3u8" in text or "youtube.com" in text or "youtu.be" in text

def resolve_stream(url):
    if "m3u8" in url:
        return url
    return subprocess.check_output(
        ["yt-dlp", "-g", url]
    ).decode().strip()

@app.on_message(filters.private & filters.user(OWNER_ID))
def owner_handler(_, message):
    url = message.text

    if not is_stream_url(url):
        message.reply("❌ Geçersiz link")
        return

    message.reply("📡 Canlı yayına aktarılıyor...")

    stream_url = resolve_stream(url)

    calls.join_group_call(
        CHANNEL_ID,
        InputStream(
            InputVideoStream(stream_url),
            InputAudioStream(stream_url)
        )
    )

@app.on_message(filters.private & filters.user(OWNER_ID) & filters.command("stop"))
def stop_stream(_, message):
    calls.leave_group_call(CHANNEL_ID)
    message.reply("⛔ Yayın durduruldu")

@app.on_message(filters.private & filters.user(OWNER_ID) & filters.command("status"))
def status(_, message):
    if calls.active_calls:
        message.reply("🔴 Yayın aktif")
    else:
        message.reply("⚫ Yayın yok")

print("✅ Userbot başlatılıyor...")
app.start()
calls.start()
print("🚀 Canlı yayın userbot hazır (Pyrogram V1)")
app.idle()
