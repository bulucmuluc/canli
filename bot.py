import asyncio
import os
import subprocess

from pyrogram import Client, filters
from ntgcalls import NTgCalls
from dotenv import load_dotenv

# =====================
# ENV
# =====================
load_dotenv()

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
STRING_SESSION = os.getenv("STRING_SESSION")

OWNER_ID = int(os.getenv("OWNER_ID"))
TARGET_CHAT_ID = int(os.getenv("TARGET_CHAT_ID"))

VIDEO_FILE = os.getenv("VIDEO_FILE", "stream.mp4")

# =====================
# PYROGRAM USERBOT (STRING)
# =====================
app = Client(
    session_name=STRING_SESSION,
    api_id=API_ID,
    api_hash=API_HASH,
    in_memory=True
)

calls = NTgCalls(app)

# =====================
# STREAM HAZIRLA
# =====================
def prepare_stream(url: str):
    if os.path.exists(VIDEO_FILE):
        os.remove(VIDEO_FILE)

    subprocess.run(
        [
            "yt-dlp",
            "-f", "bestvideo+bestaudio/best",
            "-o", VIDEO_FILE,
            url
        ],
        check=True
    )

# =====================
# KOMUTLAR (SADECE OWNER)
# =====================
@app.on_message(filters.private & filters.user(OWNER_ID))
async def commands(_, message):
    text = message.text or ""

    if text.startswith("/play"):
        args = text.split(maxsplit=1)
        if len(args) < 2:
            return await message.reply("❌ Kullanım:\n/play <youtube | m3u8 link>")

        url = args[1]
        await message.reply("⏬ Link hazırlanıyor...")

        try:
            prepare_stream(url)
        except Exception as e:
            return await message.reply(f"❌ Download/stream hatası:\n`{e}`")

        await message.reply("🎬 Yayına giriyorum...")

        try:
            await calls.join_group_call(
                TARGET_CHAT_ID,
                input_video=VIDEO_FILE,
                input_audio=VIDEO_FILE,
            )
            await message.reply("✅ Yayın başladı")
        except Exception as e:
            await message.reply(f"❌ Yayın hatası:\n`{e}`")

    elif text.startswith("/stop"):
        try:
            await calls.leave_group_call(TARGET_CHAT_ID)
            await message.reply("🛑 Yayın durduruldu")
        except Exception as e:
            await message.reply(f"❌ Hata:\n`{e}`")

    elif text.startswith("/ping"):
        await message.reply("🏓 Pong")

# =====================
# MAIN
# =====================
async def main():
    await app.start()
    await calls.start()
    print("✅ USERBOT hazır | Hedef chat:", TARGET_CHAT_ID)
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())
