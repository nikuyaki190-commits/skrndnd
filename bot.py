#!/usr/bin/env python3
"""
Username:Password Generator Bot (Discord) - single file, siap jalan di Termux.

Pertama kali dijalankan, bot akan minta:
  1. Token bot  (paste, tidak tampil di layar)
  2. ID / link channel tujuan  (paste)
Keduanya disimpan lokal (config.json & settings.json) dan TIDAK ikut ke GitHub.

Perintah:
  !gen <jumlah>        generate user:pw, kirim file <jumlah>username_random.txt
  !auto on|off         hidupkan / matikan auto kirim
  !autocount <jumlah>  jumlah akun tiap auto kirim
  !autohours <jam>     interval auto kirim (boleh desimal, min 0.1)
  !pwlen <8-32>        panjang password
  !setchannel          set channel tujuan = channel tempat command dipakai
  !status              lihat pengaturan saat ini
  !help                daftar perintah
"""
import getpass
import io
import json
import os
import random
import secrets
import string
from pathlib import Path

import discord
from discord.ext import commands, tasks

# ================= PENGATURAN =================
REQUIRE_ADMIN = False        # False = semua role bebas pakai. True = hanya Administrator
MAX_COUNT = 5000             # batas maksimal per generate
GEN_COOLDOWN_SECONDS = 10    # jeda !gen per user (anti spam)
CONFIG_FILE = Path("config.json")        # berisi token (jangan di-upload)
SETTINGS_FILE = Path("settings.json")    # pengaturan bot
OLD_USERNAMES_FILE = Path("username_only.txt")   # opsional: username yang dihindari
# ==============================================

FIRST = '''Aiden Adrian Alex Alexander Andrew Archer Asher Austin Axel Blake Brandon Brooks Caleb Cameron Carter Chase Cole Connor Damian Daniel Dante David Declan Dominic Dylan Eli Elijah Elliot Ethan Evan Ezra Felix Finn Gabriel Gavin Grayson Harrison Hudson Hunter Ian Isaac Jack Jackson Jacob James Jasper Jaxon Jayden Jonah Jordan Julian Kai Kayden Knox Landon Leo Levi Liam Logan Luca Lucas Maddox Mason Mateo Miles Nathan Noah Nolan Oliver Owen Parker Phoenix Reid Riley River Rowan Ryan Samuel Sebastian Silas Theo Tristan Tyler Vincent Wesley Wyatt Xavier Zane Ava Amelia Aria Aubrey Aurora Bella Brielle Brooke Camila Charlotte Chloe Claire Daisy Delilah Eleanor Elena Eliana Ella Ellie Emilia Emily Evelyn Freya Gianna Grace Harper Hazel Isla Ivy Jade Jasmine Julia Layla Leah Lily Luna Lydia Madison Maya Mia Naomi Natalie Nora Nova Olivia Paisley Penelope Piper Quinn Rose Ruby Sadie Scarlett Sienna Skylar Sophia Stella Violet Willow Zoe'''.split()
WORDS = '''Aero Aether Alpha Apex Arc Arctic Arrow Astral Atlas Aurora Avalon Azure Banshee Bastion Blaze Bloom Bolt Breeze Briar Bronze Cinder Cipher Cobra Comet Cosmic Crimson Crown Crystal Cyber Dagger Dawn Delta Diamond Drift Echo Eclipse Ember Emerald Enigma Eternal Falcon Feral Fierce Flash Flint Flux Frost Fury Galaxy Gambit Ghost Glimmer Glitch Glory Gravity Griffin Halo Haven Haze Helix Hero Horizon Hyper Ignite Inferno Infinity Iron Ivory Jade Javelin Jet Karma Knight Legacy Legend Lightning Lion Lunar Lynx Matrix Mayhem Meteor Midnight Mirage Monarch Moon Mystic Neon Neptune Night Noble Nova Obsidian Ocean Odyssey Onyx Orbit Orion Outlaw Panther Paradox Phantom Phoenix Pixel Plasma Polaris Prism Pulse Quantum Quest Radiant Raider Raven Rebel Reign Rift Rogue Royal Rune Saber Sage Scarlet Shadow Shimmer Silver Skyline Solar Sonic Spark Specter Spirit Starlight Stellar Storm Striker Summit Tempest Thunder Titan Twilight Typhoon Umbra Valiant Valor Velocity Velvet Venom Vesper Viper Vision Void Voltage Vortex Voyager Warrior Wander Wraith Zenith Zephyr Zodiac'''.split()
MAX_LEN = 20
PW_SYMBOLS = "!@#$%&*"   # tanpa ":" supaya format user:pw tidak rusak

DEFAULTS = {
    "channel_id": None,
    "auto_on": False,
    "auto_count": 100,
    "auto_hours": 24.0,
    "pw_len": 12,
}


# ---------------- config & settings ----------------
def read_json(path: Path) -> dict:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def write_json(path: Path, data: dict):
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    try:
        os.chmod(path, 0o600)
    except Exception:
        pass


settings = {**DEFAULTS, **read_json(SETTINGS_FILE)}


def save_settings():
    write_json(SETTINGS_FILE, settings)


def parse_channel_id(raw: str):
    """Terima ID polos atau link Discord (ambil angka paling akhir)."""
    last = raw.strip().rstrip("/").split("/")[-1]
    return int(last) if last.isdigit() else None


def setup_credentials() -> str:
    cfg = read_json(CONFIG_FILE)
    token = os.getenv("DISCORD_TOKEN") or cfg.get("token")
    if not token:
        token = getpass.getpass(
            "Paste token bot Discord (tidak tampil saat paste, itu normal): "
        ).strip()
        if not token:
            raise SystemExit("Token kosong. Dibatalkan.")
        cfg["token"] = token
        write_json(CONFIG_FILE, cfg)
        print("Token tersimpan di config.json")
    if not settings.get("channel_id"):
        raw = input(
            "Paste ID / link channel tujuan (Enter = lewati, nanti pakai !setchannel): "
        )
        cid = parse_channel_id(raw) if raw.strip() else None
        if cid:
            settings["channel_id"] = cid
            save_settings()
            print(f"Channel tujuan: {cid}")
        elif raw.strip():
            print("Format channel tidak dikenali, dilewati.")
    return token


# ---------------- generator ----------------
def build_username() -> str:
    first = random.choice(FIRST)
    a, b = random.sample(WORDS, 2)
    n = str(random.randint(1, 9999))
    choices = [
        first + a,
        first + n + a,
        first + a + n,
        first + a + random.choice(["X", "XO", "HQ", "GG", "FX"]),
        a + first,
        first + a + b,
    ]
    return "".join(
        c for c in random.choice(choices) if c in string.ascii_letters + string.digits
    )[:MAX_LEN]


def build_password(length: int) -> str:
    pool = string.ascii_letters + string.digits + PW_SYMBOLS
    while True:
        pw = "".join(secrets.choice(pool) for _ in range(length))
        if (
            any(c.islower() for c in pw)
            and any(c.isupper() for c in pw)
            and any(c.isdigit() for c in pw)
            and any(c in PW_SYMBOLS for c in pw)
        ):
            return pw


def load_old() -> set:
    if not OLD_USERNAMES_FILE.exists():
        return set()
    text = OLD_USERNAMES_FILE.read_text(encoding="utf-8", errors="ignore")
    return {s.strip().casefold() for s in text.splitlines() if s.strip()}


def generate(count: int) -> list:
    old = load_old()
    names = set()
    attempts = 0
    while len(names) < count and attempts < count * 50:
        attempts += 1
        name = build_username()
        if len(name) >= 4 and name.casefold() not in old:
            names.add(name)
    rows = [f"{n}:{build_password(settings['pw_len'])}" for n in names]
    random.shuffle(rows)
    return rows


def make_file(rows: list) -> discord.File:
    data = io.BytesIO(("\n".join(rows) + "\n").encode("utf-8"))
    return discord.File(data, filename=f"{len(rows)}username_random.txt")


# ---------------- bot ----------------
intents = discord.Intents.default()
intents.message_content = True


class UsernameBot(commands.Bot):
    async def setup_hook(self):
        apply_interval()
        if settings["auto_on"] and not auto_task.is_running():
            auto_task.start()


bot = UsernameBot(command_prefix="!", intents=intents, help_command=None)


@tasks.loop(hours=24)
async def auto_task():
    # iterasi pertama jalan langsung saat start -> dilewati, kirim pertama setelah 1 interval
    if auto_task.current_loop == 0:
        return
    channel = bot.get_channel(settings["channel_id"] or 0)
    if channel is None:
        print("Channel tujuan belum diset / bot tidak punya akses. Pakai !setchannel.")
        return
    rows = generate(settings["auto_count"])
    await channel.send(f"Auto-generate: {len(rows)} akun (user:pw)", file=make_file(rows))


@auto_task.before_loop
async def _before_auto():
    await bot.wait_until_ready()


def apply_interval():
    auto_task.change_interval(hours=settings["auto_hours"])


def restart_auto():
    apply_interval()
    if settings["auto_on"]:
        if auto_task.is_running():
            auto_task.restart()
        else:
            auto_task.start()
    elif auto_task.is_running():
        auto_task.cancel()


def access():
    async def predicate(ctx):
        if not REQUIRE_ADMIN:
            return True
        return ctx.guild is not None and ctx.author.guild_permissions.administrator

    return commands.check(predicate)


@bot.event
async def on_ready():
    print(f"Login sebagai {bot.user} (ID: {bot.user.id})")


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        await ctx.send(f"Tunggu {error.retry_after:.0f} detik lagi.")
    elif isinstance(error, commands.CheckFailure):
        await ctx.send("Perintah ini khusus admin.")
    elif isinstance(error, (commands.BadArgument, commands.MissingRequiredArgument)):
        await ctx.send("Format salah. Ketik `!help` untuk daftar perintah.")
    elif isinstance(error, commands.CommandNotFound):
        pass
    else:
        print("Error:", repr(error))
        await ctx.send("Terjadi error, cek log bot.")


@bot.command(name="help")
@access()
async def help_cmd(ctx):
    await ctx.send(
        "**Perintah:**\n"
        "`!gen <jumlah>` generate & kirim file user:pw\n"
        "`!auto on|off` auto kirim\n"
        "`!autocount <jumlah>` jumlah per auto kirim\n"
        "`!autohours <jam>` interval auto kirim\n"
        "`!pwlen <8-32>` panjang password\n"
        "`!setchannel` channel ini jadi tujuan\n"
        "`!status` lihat pengaturan"
    )


@bot.command(name="gen")
@access()
@commands.cooldown(1, GEN_COOLDOWN_SECONDS, commands.BucketType.user)
async def gen(ctx, count: int):
    if not 1 <= count <= MAX_COUNT:
        gen.reset_cooldown(ctx)
        return await ctx.send(f"Pilih angka 1–{MAX_COUNT}.")
    rows = generate(count)
    channel = bot.get_channel(settings["channel_id"] or 0) or ctx.channel
    await channel.send(f"{len(rows)} akun (user:pw):", file=make_file(rows))
    if channel.id != ctx.channel.id:
        await ctx.send(f"Terkirim ke <#{channel.id}>.")


@bot.command(name="auto")
@access()
async def auto(ctx, state: str):
    state = state.lower()
    if state not in ("on", "off"):
        return await ctx.send("Pakai `!auto on` atau `!auto off`.")
    if state == "on" and not settings["channel_id"]:
        return await ctx.send("Channel tujuan belum diset. Pakai `!setchannel` dulu.")
    settings["auto_on"] = state == "on"
    save_settings()
    restart_auto()
    if settings["auto_on"]:
        await ctx.send(
            f"Auto kirim ON: {settings['auto_count']} akun tiap {settings['auto_hours']:g} jam "
            f"(kiriman pertama setelah {settings['auto_hours']:g} jam)."
        )
    else:
        await ctx.send("Auto kirim OFF.")


@bot.command(name="autocount")
@access()
async def autocount(ctx, count: int):
    if not 1 <= count <= MAX_COUNT:
        return await ctx.send(f"Pilih angka 1–{MAX_COUNT}.")
    settings["auto_count"] = count
    save_settings()
    await ctx.send(f"Jumlah auto kirim: {count} akun.")


@bot.command(name="autohours")
@access()
async def autohours(ctx, hours: float):
    if not 0.1 <= hours <= 720:
        return await ctx.send("Pilih antara 0.1 – 720 jam.")
    settings["auto_hours"] = hours
    save_settings()
    restart_auto()
    await ctx.send(f"Interval auto kirim: tiap {hours:g} jam.")


@bot.command(name="pwlen")
@access()
async def pwlen(ctx, length: int):
    if not 8 <= length <= 32:
        return await ctx.send("Panjang password 8–32.")
    settings["pw_len"] = length
    save_settings()
    await ctx.send(f"Panjang password: {length} karakter.")


@bot.command(name="setchannel")
@access()
async def setchannel(ctx):
    settings["channel_id"] = ctx.channel.id
    save_settings()
    await ctx.send(f"Channel tujuan diubah ke <#{ctx.channel.id}>.")


@bot.command(name="status")
@access()
async def status(ctx):
    cid = settings["channel_id"]
    await ctx.send(
        f"**Status**\n"
        f"Auto kirim: {'ON' if settings['auto_on'] else 'OFF'}\n"
        f"Jumlah per kirim: {settings['auto_count']}\n"
        f"Interval: {settings['auto_hours']:g} jam\n"
        f"Panjang password: {settings['pw_len']}\n"
        f"Channel tujuan: {f'<#{cid}>' if cid else 'belum diset'}"
    )


if __name__ == "__main__":
    tok = setup_credentials()
    try:
        bot.run(tok)
    except discord.LoginFailure:
        CONFIG_FILE.unlink(missing_ok=True)
        raise SystemExit("Token salah. Token lama dihapus, jalankan ulang dan paste token yang benar.")
