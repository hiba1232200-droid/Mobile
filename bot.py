import telebot
import requests
from bs4 import BeautifulSoup
import urllib.parse

# ضع توكن البوت هنا من BotFather
BOT_TOKEN = "9064818159:AAEaFww1D-8JgIqdbZZCp_VgLkVA6y4zh1E"
bot = telebot.TeleBot(BOT_TOKEN)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
}

user_choices = {}

def search_gsmarena(phone_name):
    query = urllib.parse.quote(phone_name)
    url = f"https://www.gsmarena.com/res.php3?sSearch={query}"
    res = requests.get(url, headers=HEADERS, timeout=10)
    soup = BeautifulSoup(res.text, "html.parser")
    
    makers = soup.find("div", class_="makers")
    if not makers:
        return None
    
    first_phone = makers.find("a")
    if not first_phone:
        return None
        
    phone_url = "https://www.gsmarena.com/" + first_phone["href"]
    title = first_phone.find("span").get_text(separator=" ").strip()
    return title, phone_url

def get_specs(phone_url):
    res = requests.get(phone_url, headers=HEADERS, timeout=10)
    soup = BeautifulSoup(res.text, "html.parser")
    
    specs = {}
    def get_val(data_spec):
        el = soup.find(attrs={"data-spec": data_spec})
        return el.get_text(strip=True) if el else "غير متوفر"

    specs["screen"] = get_val("displaysize-hl") + " | " + get_val("displayres-hl")
    specs["chipset"] = get_val("chipset-hl")
    specs["ram"] = get_val("ramsize-hl") + " GB RAM"
    specs["camera"] = get_val("camerapixels-hl") + " MP"
    specs["battery"] = get_val("batsize-hl") + " mAh"
    return specs

@bot.message_handler(commands=['start'])
def start(message):
    user_choices[message.chat.id] = {}
    bot.reply_to(
        message,
        "أهلاً بك في بوت مقارنة الهواتف (سامسونج - شاومي - ريدمي) 📱\n\n"
        "أرسل اسم **الموبايل الأول** بالإنجليزي (مثال: `Samsung S24 Ultra`):",
        parse_mode="Markdown"
    )

@bot.message_handler(func=lambda m: True)
def handle_phones(message):
    chat_id = message.chat.id
    text = message.text.strip()
    
    if chat_id not in user_choices or "phone1" not in user_choices[chat_id]:
        bot.send_chat_action(chat_id, 'typing')
        result = search_gsmarena(text)
        if not result:
            bot.reply_to(message, "❌ ما لقيت هاد الموبايل، جرب تكتب اسمه بالإنجليزي بشكل أوضح (مثال: `Redmi Note 14 Pro+`).", parse_mode="Markdown")
            return
        user_choices[chat_id] = {"phone1": result}
        bot.reply_to(message, f"✅ تم اختيار الأول: **{result[0]}**\n\nهلق أرسل اسم **الموبايل الثاني** للمقارنة:", parse_mode="Markdown")
    else:
        bot.send_chat_action(chat_id, 'typing')
        result2 = search_gsmarena(text)
        if not result2:
            bot.reply_to(message, "❌ ما لقيت الموبايل الثاني، اكتب اسمه مرة تانية:")
            return
            
        p1_name, p1_url = user_choices[chat_id]["phone1"]
        p2_name, p2_url = result2
        
        s1 = get_specs(p1_url)
        s2 = get_specs(p2_url)
        
        reply = (
            f"⚔️ **مقارنة المواصفات المباشرة:**\n\n"
            f"1️⃣ **{p1_name}**\n"
            f"2️⃣ **{p2_name}**\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"🖥 **الشاشة:**\n• {s1['screen']}\n• {s2['screen']}\n\n"
            f"⚙️ **المعالج:**\n• {s1['chipset']}\n• {s2['chipset']}\n\n"
            f"💾 **الرام:**\n• {s1['ram']}  🆚  {s2['ram']}\n\n"
            f"📸 **الكاميرا:**\n• {s1['camera']}  🆚  {s2['camera']}\n\n"
            f"🔋 **البطارية:**\n• {s1['battery']}  🆚  {s2['battery']}\n"
        )
        bot.reply_to(message, reply, parse_mode="Markdown")
        # إعادة التعيين لمقارنة جديدة
        user_choices[chat_id] = {}
        bot.send_message(chat_id, "🔄 أرسل اسم موبايل جديد لبدء مقارنة أخرى:")

bot.infinity_polling()
