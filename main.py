import os
import threading
from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from moviepy.editor import ImageClip, AudioFileClip

TOKEN = "9116615125:AAHRb0dOk7FL9yMBnsJQt99WpAUEyZbmp2U"

# Render ko khush rakhne ke liye chhota sa server
app_flask = Flask(__name__)
@app_flask.route('/')
def home():
    return "Bot Live Hai!"

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app_flask.run(host="0.0.0.0", port=port)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hi! Mujhe ek Photo bhejo, fir ek Song bhejo. Main Video bana dunga.")

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo = await update.message.photo[-1].get_file()
    await photo.download_to_drive("photo.jpg")
    context.user_data["photo"] = True
    await update.message.reply_text("Photo mil gayi! Ab Song bhejo.")

async def handle_audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if "photo" not in context.user_data:
        await update.message.reply_text("Pehle Photo bhejo!")
        return
    await update.message.reply_text("Video ban raha hai, thoda wait karo...")
    audio_file = await update.message.audio.get_file() if update.message.audio else await update.message.voice.get_file()
    await audio_file.download_to_drive("song.mp3")
    audio = AudioFileClip("song.mp3")
    clip = ImageClip("photo.jpg").set_duration(audio.duration)
    clip = clip.set_audio(audio)
    clip.write_videofile("output.mp4", fps=24, codec="libx264", audio_codec="aac")
    await update.message.reply_video(video=open("output.mp4", "rb"), caption="Ho gaya! 🔥")
    os.remove("photo.jpg")
    os.remove("song.mp3")
    os.remove("output.mp4")
    context.user_data.clear()

def main():
    threading.Thread(target=run_flask, daemon=True).start()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.AUDIO | filters.VOICE, handle_audio))
    app.run_polling()

if __name__ == "__main__":
    main()
