import requests
from gtts import gTTS
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from moviepy.editor import ImageClip, AudioFileClip
import os
from flask import Flask
import threading

BOT_TOKEN = os.environ.get("BOT_TOKEN")
app_flask = Flask(__name__)

@app_flask.route('/')
def home():
    return "Bot Chal Raha Hai!"

async def video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Maa Durga ke 9 naam wali video ban rahi hai... 2 min ruko...")
    kahani = "Maa Durga ke 9 naam. Pehla Shailputri, Dusra Brahmacharini, Teesra Chandraghanta, Chautha Kushmanda, Panchva Skandamata, Chhatha Katyayani, Saatva Kalaratri, Aathva Mahagauri, Nauva Siddhidatri. Jai Mata Di."
    photo_url = "https://image.pollinations.ai/prompt/maa durga 9 roop beautiful indian goddess"
    photo = requests.get(photo_url).content
    open("photo.jpg", "wb").write(photo)
    voice = gTTS(text=kahani, lang='hi')
    voice.save("voice.mp3")
    audio = AudioFileClip("voice.mp3")
    clip = ImageClip("photo.jpg").set_duration(audio.duration).set_audio(audio)
    clip.write_videofile("final_video.mp4", fps=24)
    await update.message.reply_video(video=open("final_video.mp4", "rb"), caption="Maa Durga ke 9 naam - Jai Mata Di")

def run_bot():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("video", video))
    app.run_polling()

threading.Thread(target=run_bot).start()

if __name__ == "__main__":
    app_flask.run(host="0.0.0.0", port=10000)
