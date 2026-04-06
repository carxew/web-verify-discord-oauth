import nextcord
from nextcord.ext import commands
import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

intents = nextcord.Intents.default()
intents.members = True

bot = commands.Bot(intents=intents)

VERIFY_URL = os.getenv("VERIFY_URL")

class VerifyView(nextcord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

        self.add_item(
            nextcord.ui.Button(
                label="ยืนยันตัวตน",
                style=nextcord.ButtonStyle.link,
                url=VERIFY_URL,
                emoji=nextcord.PartialEmoji(
                    name="3055blackverify",
                    id=1490536096227135538,
                    animated=True
                )
            )
        )

@bot.event
async def on_ready():
    print(f"Bot Ready: {bot.user}")
    bot.add_view(VerifyView())

@bot.slash_command(name="verify", description="ยืนยันตัวตนเพื่อเข้าใช้งานเซิร์ฟเวอร์")
async def verify(interaction: nextcord.Interaction):

    embed = nextcord.Embed(
        title="ระบบยืนยันตัวตน เพื่อเข้าโซนลับ <:OtherWorld33:1490535225896337529>",
        description=(
            "### - กรุณายืนยันตัวตน กดปุ่มยืนยันตัวตนข้างล่าง <a:Flash:1490537261476085971>\n"
            "### - หากไม่มีการยืนยันจะไม่สามารถเข้าถึงโซนลับเเจกคลิปฟรีได้ <:1233974898779488406:1490537320787607755>\n"
            "### - หลังยืนยันจะได้รับยศอัตโนมัติ <:star:1490528291461791916>"
        ),
        color=0x663399 
    )

    embed.set_image(
        url="https://img2.pic.in.th/systemsersex.png"
    )

    embed.set_footer(text="Verify System สำหรับยืนยันตัวตน [เท่านั้น]")

    await interaction.response.send_message(
        embed=embed,
        view=VerifyView(),
        ephemeral=False
    )

bot.run(TOKEN)