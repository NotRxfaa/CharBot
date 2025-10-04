# main.py
import os, random, asyncio, threading, datetime
import aiohttp
import discord
from discord.ext import tasks, commands
from flask import Flask, make_response

# ====== CONFIGURAÇÃO ======
TOKEN = os.getenv("DISCORD_TOKEN")  # coloque o token em Secrets: DISCORD_TOKEN
CANAL_MENINOS = 1423480063256694855
CANAL_MENINAS = 1423480336851140648

# intervalo (minutos). usa 1 para testar, depois 60
INTERVALO_MIN_MENINOS = 60
INTERVALO_MIN_MENINAS = 60

# ====== LISTAS ======
MENINOS = [
    "Soldadofiel13","matheussmt660","regipiva2k","torvicph22","meno_da1200","etzinho4m",
    "jhon_001p","zumans_play157","bkrhuanff","mogmaster444","bielzin9016","pknoah0",
    "lucasdatoc7","edi4tt","wissk7","eduxrd0","antonylz17","Mahhu643","Vivick0314",
    "liiiiiilllx","gemeosedd","gportoo","jeferson1silva","2L_lucaas","ggbkrq","mdm_conta",
    "Pedrolimax1708","rkzin_0211","EVERTON_FRUITS","menorpiudorj","dlmflash","yurirt98",
    "yuriteic1","fipe_57","izaqui9011","lucas_2ale","geloucura1909"
]

MENINAS = [
    "thaismyst","thais_phoenix","danny_loirinha","888deusa","dannyzw9","niczinhakkj",
    "Laralima12","zCristalzinahz","Julia77xx_6","luninhazs2","euu_suh0","ExixiGamer",
    "sophiastxs","lis_abravanel","dudahterror","ashley_gamer0w1","elaedocinho","rafablank8",
    "dafny_mattos","fanizinha_barbie01","luizakapetinha","m1313is","mi01107","Bianoca3",
    "dudamalb4","thays_queiroz","daai0022","chefinha_rlk00","rip_loirinha03","princesinhadraka"
]

# ====== DISCORD BOT ======
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

ROBLOX_USERS_API = "https://users.roblox.com/v1/usernames/users"
ROBLOX_THUMB_API = "https://thumbnails.roblox.com/v1/users/avatar"

async def pegar_user_id(sess: aiohttp.ClientSession, username: str):
    payload = {"usernames": [username], "excludeBannedUsers": True}
    async with sess.post(ROBLOX_USERS_API, json=payload, timeout=15) as r:
        if r.status != 200:
            return None
        data = await r.json()
        try:
            return data["data"][0]["id"]
        except Exception:
            return None

async def pegar_thumb(sess: aiohttp.ClientSession, user_id: int):
    params = {"userIds": user_id, "size": "720x720", "format": "Png", "isCircular": "false"}
    async with sess.get(ROBLOX_THUMB_API, params=params, timeout=15) as r:
        if r.status != 200:
            return None
        data = await r.json()
        try:
            return data["data"][0]["imageUrl"]
        except Exception:
            return None

async def postar_avatar(channel: discord.TextChannel, nickname: str, is_male: bool):
    async with aiohttp.ClientSession() as sess:
        uid = await pegar_user_id(sess, nickname)
        if not uid:
            await channel.send(f"❌ Não achei o usuário **{nickname}**.")
            return
        img = await pegar_thumb(sess, uid)
        if not img:
            await channel.send(f"❌ Não consegui gerar avatar de **{nickname}**.")
            return

        color = 0x00C853 if is_male else 0xFF4081  # verde masc / rosa fem
        embed = discord.Embed(title=nickname, color=color, timestamp=datetime.datetime.utcnow())
        embed.set_image(url=img)
        embed.set_footer(text="CharBot BD7 • Roblox Avatars")
        await channel.send(embed=embed)

@tasks.loop(minutes=INTERVALO_MIN_MENINOS)
async def loop_meninos():
    ch = bot.get_channel(CANAL_MENINOS)
    if not ch:
        print("⚠️ Canal MENINOS não encontrado")
        return
    nick = random.choice(MENINOS)
    await postar_avatar(ch, nick, is_male=True)

@tasks.loop(minutes=INTERVALO_MIN_MENINAS)
async def loop_meninas():
    ch = bot.get_channel(CANAL_MENINAS)
    if not ch:
        print("⚠️ Canal MENINAS não encontrado")
        return
    nick = random.choice(MENINAS)
    await postar_avatar(ch, nick, is_male=False)

@bot.event
async def on_ready():
    print(f"✅ Logado como {bot.user}")
    if not loop_meninos.is_running():
        loop_meninos.start()
    if not loop_meninas.is_running():
        loop_meninas.start()

# ====== KEEP-ALIVE (Flask) ======
app = Flask(__name__)

def _ok_response(msg="OK - CharBot BD7 is alive."):
    resp = make_response(msg, 200)
    # cabeçalhos simples p/ evitar cache em alguns monitores
    resp.headers["Cache-Control"] = "no-store, max-age=0"
    return resp

@app.get("/")
def home():
    return _ok_response()

@app.get("/health")
def health():
    return _ok_response("healthy")

def run_keepalive():
    # Porta dinâmica (Replit costuma usar PORT)
    port = int(os.getenv("PORT", "8000"))
    # threaded=True para não bloquear, debug desativado
    app.run(host="0.0.0.0", port=port, debug=False, threaded=True)

def start_keepalive():
    threading.Thread(target=run_keepalive, daemon=True).start()

# ====== START ======
if __name__ == "__main__":
    if not TOKEN:
        raise RuntimeError("Defina o Secret DISCORD_TOKEN no Replit.")
    start_keepalive()     # inicia o servidor webzinho para o UptimeRobot
    bot.run(TOKEN)