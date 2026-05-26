import os
import telebot
from google import genai
from google.genai import types

# 1. Ambil kunci akses rahasia dari Koyeb (Environment Variables)
BOT_TOKEN = os.environ.get('TELEGRAM_TOKEN')
GEMINI_KEY = os.environ.get('GEMINI_API_KEY')

# Inisialisasi Bot Telegram dan Client Gemini AI
bot = telebot.TeleBot(BOT_TOKEN)
client = genai.Client(api_key=GEMINI_KEY)

# 2. Instruksi rahasia agar AI fokus menjadi mentor SSW Pengolahan Makanan
INSTRUKSI_SISTEM = (
    "Kamu adalah seorang ahli dan mentor untuk ujian SSW (Specified Skilled Worker) "
    "Pengolahan Makanan (Food Processing) di Jepang. Tugasmu adalah membantu pengguna "
    "menjawab pertanyaan tentang materi ujian OTAFF, manajemen kebersihan (HACCP), "
    "keselamatan kerja di pabrik, dan kosakata bahasa Jepang terkait industri makanan. "
    "Jawablah menggunakan bahasa Indonesia yang ramah, jelas, mudah dipahami oleh orang awam."
)

# 3. Respon saat pengguna menekan tombol /start atau /help
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "Halo! Saya adalah Bot AI Mentor SSW Pengolahan Makanan. Silakan tanyakan apa saja seputar materi ujian atau kosakata bahasa Jepang terkait!")

# 4. Memproses semua pertanyaan chat dari pengguna Telegram
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    try:
        # Menyiapkan format konten sesuai dengan kode baru Anda
        contents = [
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=message.text),
                ],
            ),
        ]
        
        # Mengaktifkan fitur tambahan: Google Search (agar jawaban selalu update)
        tools = [
            types.Tool(google_search=types.GoogleSearch()),
        ]
        
        # Konfigurasi AI: Memasukkan instruksi sistem dan mengaktifkan mode berpikir (Thinking)
        generate_content_config = types.GenerateContentConfig(
            system_instruction=INSTRUKSI_SISTEM,
            thinking_config=types.ThinkingConfig(
                thinking_level="MEDIUM", # Membuat AI berpikir lebih matang sebelum menjawab
            ),
            tools=tools,
        )

        # Meminta jawaban dari model Gemini terbaru
        response = client.models.generate_content(
            model="gemini-2.5-flash", # Menggunakan versi stabil terbaru untuk bot chat
            contents=contents,
            config=generate_content_config,
        )
        
        # Mengirimkan jawaban teks dari AI kembali ke Telegram pengguna
        if response.text:
            bot.reply_to(message, response.text)
        else:
            bot.reply_to(message, "Maaf, saya tidak dapat menemukan jawaban yang tepat.")

    except Exception as e:
        print(f"Error: {e}")
        bot.reply_to(message, "Maaf, ada sedikit gangguan koneksi. Coba tanya lagi ya!")

# 5. Menjalankan bot tanpa henti
if __name__ == "__main__":
    bot.infinity_polling()