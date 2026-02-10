import os
import subprocess
from pyrogram import Client, filters
from pyrogram.session import StringSession
from pytgcalls import PyTgCalls
from pytgcalls.types.input_stream import AudioVideoPiped
from dotenv import load_dotenv

load_dotenv()

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
SESSION = os.getenv("PYROGRAM_STRING")
CHANNEL_ID = int(os.getenv("TARGET_CHANNEL"))
OWNER_ID = int(os.getenv("OWNER_ID"))

app = Client(
    name="userbot",
    session_string=SESSION,
    api_id=API_ID,
    api_hash=API_HASH
)

calls = PyTgCalls(app)


def is_valid_url(text: str) -> bool:
    if not text:
        return False
    return any(x in text for x in ["m3u8", "youtube.com", "youtu.be"])


def get_stream_url(url: str) -> str:
    if "m3u8" in url:
        return url
    return subprocess.check_output(
        ["yt-dlp", "-g", url]
    ).decode().strip()


@app.on_message(filters.private & filters.user(OWNER_ID))
async def owner_message(_, message):
    url = message.text

    if not is_valid_url(url):
        await message.reply("❌ Geçersiz link")
        return

    await message.reply("📡 Canlı yayına bağlanıyorum...")

    stream = get_stream_url(url)

    await calls.join_group_call(
        CHANNEL_ID,
        AudioVideoPiped(stream)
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
        await message.reply("⚫ Aktif yayın yok")


async def main():
    await app.start()
    await calls.start()
    print("🚀 Userbot hazır (V2 + pytgcalls v3)")
    await app.idle()

app.run(main())
