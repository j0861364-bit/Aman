 import os, requests, time
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from gtts import gTTS
from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips
from flask import Flask
import threading

TOKEN = os.environ.get("9116615125:AAHRb0dOk7FL9yMBnsJQt99WpAUEyZbmp2U")

app_flask = Flask(__name__)
@app_flask.route('/')
def home():
    return "Bot Chal Raha Hai"

def run_flask():
    app_flask.run(host="0.0.0.0", port=10000)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Kahani bhej de, main 15 photo wali badhiya video bana dunga! 🔥")

async def make_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    story = update.message.text
    if len(story) < 50:
        await update.message.reply_text("Kahani thodi lambi bhej, kam se kam 3-4 line.")
        return

    await update.message.reply_text("Video ban rahi hai... 15 photo banenge, 8-10 min lagega, ruk ja 🙏")

    try:
        # 1. Voice
        tts = gTTS(text=story, lang='hi', slow=False)
        tts.save("voice.mp3")

        # 2. 15 Photo
        images = []
        chunk = len(story)//15
        for i in range(15):
            part = story[i*chunk:(i+1)*chunk] if i < 14 else story[i*chunk:]
            prompt = "cinematic, horror story scene, dark, high quality, detailed, " + part[:120].replace("\n", " ")
            url = f"https://image.pollinations.ai/prompt/{requests.utils.quote(prompt)}?width=1280&height=720&seed={int(time.time())+i}&nologo=true"
            r = requests.get(url, timeout=60)
            open(f"img{i}.jpg", "wb").write(r.content)
            images.append(f"img{i}.jpg")
            time.sleep(1)

        # 3. Video
        audio = AudioFileClip("voice.mp3")
        duration = audio.duration / 15
        clips = []
        for img in images:
            clip = ImageClip(img).set_duration(duration).resize((1280, 720))
            clips.append(clip)
        final = concatenate_videoclips(clips, method="compose")
        final = final.set_audio(audio)
        final.write_videofile("final_video.mp4", fps=24, codec="libx264", audio_codec="aac", logger=None)

        await update.message.reply_video(video=open("final_video.mp4", "rb"), caption="Ho gayi teri 15 photo wali video! 🔥")

    except Exception as e:
        await update.message.reply_text(f"Galti ho gayi: {e}")

def main():
    threading.Thread(target=run_flask, daemon=True).start()
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, make_video))
    print("Bot Started...")
    app.run_polling()

if __name__ == "__main__":
    main()
