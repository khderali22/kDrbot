import os
import re
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
import yt_dlp

# --- بياناتك الشخصية مدمجة بالكامل ---
TOKEN = "8470432008:AAGQMeVUTlXZCd9sE_S9cH2AwFTwiaHHD6E"
ADMIN_ID = 5471450577 
# ضع يوزر قناتك هنا (مثال: @KdrTech) ليعمل الاشتراك الإجباري
CH_USERNAME = "@KdrBot_Channel" 
# ------------------------------------

async def check_subscribe(user_id, context):
    try:
        member = await context.bot.get_chat_member(chat_id=CH_USERNAME, user_id=user_id)
        return member.status in ['member', 'administrator', 'creator']
    except:
        return True # إذا لم تكن هناك قناة، سيعمل البوت تلقائياً

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    # إشعار فوري لك عند دخول أي شخص
    try:
        await context.bot.send_message(
            chat_id=ADMIN_ID, 
            text=f"🔔 **مستخدم جديد:**\n👤 الاسم: {user.full_name}\n🆔 الايدي: `{user.id}`\n🔗 اليوزر: @{user.username}"
        )
    except: pass

    if not await check_subscribe(user.id, context):
        keyboard = [[InlineKeyboardButton("📢 اشترك في القناة", url=f"https://t.me/{CH_USERNAME.replace('@','')}")]]
        await update.message.reply_text(
            f"⚠️ أهلاً {user.first_name}، يرجى الاشتراك بقناة البوت أولاً لتتمكن من استخدامه.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    await update.message.reply_text(f"🚀 أهلاً بك في **KdrBot**\n\nأرسل لي رابط (تيك توك، إنستا، يوتيوب، فيسبوك) وسأقوم بالواجب!")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    if not url.startswith("http"): return
    
    keyboard = [
        [InlineKeyboardButton("🎬 فيديو + الوصف", callback_data=f"vid|{url}"), 
         InlineKeyboardButton("🎵 صوت MP3", callback_data=f"aud|{url}")],
        [InlineKeyboardButton("🔍 التاغات والمنشن المخفي", callback_data=f"tags|{url}")]
    ]
    await update.message.reply_text("ماذا تريد أن أفعل بالرابط؟", reply_markup=InlineKeyboardMarkup(keyboard))

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    action, url = query.data.split("|", 1)
    msg = await query.message.reply_text("⏳ جاري المعالجة بدقة...")

    try:
        if action == "vid":
            opts = {'format': 'best', 'outtmpl': 'kdr_%(id)s.%(ext)s', 'quiet': True}
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                path = ydl.prepare_filename(info)
                desc = info.get('description', 'لا يوجد وصف')
                await query.message.reply_video(video=open(path, 'rb'), caption=f"📝 الوصف الأصلي:\n{desc[:800]}...\n\nبواسطة: @KdrBot")
            os.remove(path)
            
        elif action == "aud":
            opts = {'format': 'bestaudio', 'outtmpl': 'kdr_%(id)s.mp3', 'postprocessors': [{'key': 'FFmpegExtractAudio','preferredcodec': 'mp3'}]}
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                path = ydl.prepare_filename(info).rsplit('.', 1)[0] + '.mp3'
                await query.message.reply_audio(audio=open(path, 'rb'), caption="🎵 تم التحويل بواسطة @KdrBot")
            os.remove(path)
            
        elif action == "tags":
            with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
                info = ydl.extract_info(url, download=False)
                desc = info.get('description', '')
                tags = re.findall(r"#\w+", desc)
                mens = re.findall(r"@\w+", desc)
                res = f"🏷️ **الهاشتاغات:**\n`{' '.join(tags) if tags else 'لا يوجد'}`\n\n👤 **المنشن المخفي:**\n`{' '.join(mens) if mens else 'لا يوجد'}`"
                await query.message.reply_text(res, parse_mode="Markdown")
        
        await msg.delete()
    except Exception as e:
        await msg.edit_text("❌ حدث خطأ! الرابط قد يكون خاصاً أو غير مدعوم.")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("KdrBot شغال 100%...")
    app.run_polling()

if __name__ == '__main__': main()
