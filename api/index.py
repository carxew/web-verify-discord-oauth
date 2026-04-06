from flask import Flask, redirect, request, render_template
import requests
import os
from dotenv import load_dotenv

# โหลดไฟล์ .env เฉพาะตอนรันเครื่องตัวเอง (บน Vercel ให้ตั้งค่าใน Dashboard)
load_dotenv()

app = Flask(__name__)

# ดึงค่าจาก Environment Variables
CLIENT_ID     = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
REDIRECT_URI  = os.getenv("REDIRECT_URI")
BOT_TOKEN     = os.getenv("BOT_TOKEN")

# เซิร์ฟหลัก
MAIN_SERVER_ID = os.getenv("GUILD_MAIN_ID")
MAIN_ROLE_ID   = os.getenv("ROLE_MAIN_ROLE_ID")

# เซิร์ฟรอง (ทำเป็น List และกรองค่าว่างออก)
SECONDARY_SERVERS = [
    os.getenv("GUILD2_ID"),
    os.getenv("GUILD3_ID"),
    os.getenv("GUILD4_ID"),
    os.getenv("GUILD5_ID"),
    os.getenv("GUILD6_ID")
]
SECONDARY_SERVERS = [g for g in SECONDARY_SERVERS if g]

API = "https://discord.com/api"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/login")
def login():
    # แนะนำให้ใช้ scope: identify และ guilds.join
    auth_url = (
        f"{API}/oauth2/authorize"
        f"?client_id={CLIENT_ID}"
        f"&response_type=code"
        f"&redirect_uri={REDIRECT_URI}"
        f"&scope=identify%20guilds.join"
    )
    return redirect(auth_url)

@app.route("/callback")
def callback():
    code = request.args.get("code")
    if not code:
        return "❌ ไม่พบ code สำหรับการยืนยันตัวตน", 400

    # 🔑 แลกเปลี่ยน Code เป็น Access Token
    token_data = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": REDIRECT_URI,
    }
    
    token_res = requests.post(
        f"{API}/oauth2/token",
        data=token_data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    ).json()

    access_token = token_res.get("access_token")
    if not access_token:
        return f"❌ ไม่สามารถดึง Access Token ได้: {token_res.get('error_description', 'Unknown Error')}", 400

    # 👤 ดึงข้อมูล User (@me)
    user_res = requests.get(
        f"{API}/users/@me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    user = user_res.json()
    user_id = user.get("id")
    username = user.get("username", "Unknown")

    if not user_id:
        return "❌ ไม่สามารถดึงข้อมูล User ID ได้", 400

    # 🔹 1. ให้ Role ในเซิร์ฟหลัก (User ต้องอยู่ในเซิร์ฟเวอร์อยู่แล้ว)
    if MAIN_SERVER_ID and MAIN_ROLE_ID:
        requests.put(
            f"{API}/guilds/{MAIN_SERVER_ID}/members/{user_id}/roles/{MAIN_ROLE_ID}",
            headers={"Authorization": f"Bot {BOT_TOKEN}"},
        )

    # 🔹 2. บังคับ Join เซิร์ฟรอง 5 เซิร์ฟ
    joined_count = 0
    for guild_id in SECONDARY_SERVERS:
        if not guild_id: continue
        
        # ใช้คำสั่ง PUT เพื่อเพิ่มสมาชิกเข้าเซิร์ฟเวอร์
        join_res = requests.put(
            f"{API}/guilds/{guild_id}/members/{user_id}",
            headers={"Authorization": f"Bot {BOT_TOKEN}"},
            json={"access_token": access_token},
        )
        if join_res.status_code in [201, 204]:
            joined_count += 1

    return render_template(
        "callback_success.html",
        username=username,
        joined_count=joined_count
    )

# สำคัญ: สำหรับ Vercel ไม่ต้องมี app.run() 
# แต่ถ้าจะรันเทสในเครื่องตัวเองให้ใช้บรรทัดล่างนี้
if __name__ == "__main__":
    app.run(debug=True)