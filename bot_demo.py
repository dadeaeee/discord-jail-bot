import discord
from discord.ext import commands
import os
from dotenv import load_dotenv

# โหลด token จาก .env
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

# ตั้งค่า intents
intents = discord.Intents.default()
intents.guilds = True
intents.members = True
intents.voice_states = True
intents.message_content = True  # เปิดอ่านข้อความผู้ใช้

bot = commands.Bot(command_prefix="!", intents=intents)

# เก็บสมาชิกที่ถูก jail และห้อง jail
jailed_members = {}  # key: member.id, value: jail_channel

# ตรวจจับการเปลี่ยนสถานะ voice
@bot.event
async def on_voice_state_update(member, before, after):
    if member.id in jailed_members:
        jail_channel = jailed_members[member.id]
        # ถ้าออกจากห้อง jail ให้ดึงกลับ
        if after.channel != jail_channel:
            try:
                await member.move_to(jail_channel)
                print(f"{member.name} ถูกดึงกลับห้องเจล!")
            except Exception as e:
                print(f"ไม่สามารถดึง {member.name} กลับได้: {e}")

# -------------------------
# คำสั่ง !jail
# -------------------------
@bot.command()
@commands.has_permissions(administrator=True)
async def jail(ctx, member: discord.Member):
    # ตรวจสอบว่า admin อยู่ใน voice channel
    if ctx.author.voice and ctx.author.voice.channel:
        jail_channel = ctx.author.voice.channel  # ห้องของ admin
        jailed_members[member.id] = jail_channel
        try:
            await member.move_to(jail_channel)
            await ctx.send(f"{member.mention} ถูกจับเข้าห้องเจล: {jail_channel.name} แล้ว!")
        except Exception as e:
            await ctx.send(f"ไม่สามารถดึง {member.mention} เข้าห้องเจลได้: {e}")
    else:
        await ctx.send("คุณต้องอยู่ใน voice channel ก่อนใช้คำสั่ง !jail")

# -------------------------
# คำสั่ง !unjail
# -------------------------
@bot.command()
@commands.has_permissions(administrator=True)
async def unjail(ctx, member: discord.Member):
    if member.id in jailed_members:
        jailed_members.pop(member.id)
        await ctx.send(f"{member.mention} ถูกปล่อยจากห้องเจลแล้ว!")
    else:
        await ctx.send(f"{member.mention} ไม่ได้ถูก jail อยู่")

# -------------------------
# Event บอทพร้อมใช้งาน
# -------------------------
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} ✅")

# รันบอท
bot.run(TOKEN)
