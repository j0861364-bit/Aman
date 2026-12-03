import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from moviepy import ImageClip, AudioFileClip

BOT_TOKEN = os.environ.get("BOT_TOKEN")

logging.basicConfig(level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hi! Mujhe ek Photo bhejo, fir ek Song bhejo. Main Video bana dunga. 🎬")

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo = update.message.photo[-1]
    file = await photo.get_file()
    await file.download_to_drive("photo.jpg")
    context.user_data["photo"] = True
    await update.message.reply_text("Photo mil gayi! ✅ Ab Song (audio/mp3) bhejo.")

async def handle_audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get("photo"):
        await update.message.reply_text("Pehle Photo bhejo!")
        return

    await update.message.reply_text("Song mil gaya! Video bana raha hu... ⏳")

    audio_file = await update.message.audio.get_file() if update.message.audio else await update.message.voice.get_file()
    await audio_file.download_to_drive("song.mp3")

    try:
        audio = AudioFileClip("song.mp3")
        clip = ImageClip("photo.jpg").with_duration(audio.duration)
        clip = clip.with_audio(audio)
        clip.write_videofile("output.mp4", fps=24, codec="libx264", audio_codec="aac")
        clip.close()
        audio.close()

        await update.message.reply_video(video=open("output.mp4", "rb"), caption="Ho gaya! 🎉")
    except Exception as e:
        await update.message.reply_text(f"Error aa gaya: {e}")

    context.user_data.clear()

if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.AUDIO | filters.VOICE, handle_audio))
    app.run_polling()
    
