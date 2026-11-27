import json
import os
from datetime import timedelta

import discord
from discord.ext import commands

PREFIX = "!"
CONFIG_FILE = "config.json"

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix=PREFIX, intents=intents, help_command=None)


def load_config():
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_config(data):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def guild_config(guild_id):
    data = load_config()
    return data.setdefault(str(guild_id), {})


async def send_log(guild, message):
    if guild is None:
        return
    cfg = guild_config(guild.id)
    channel_id = cfg.get("log_channel")
    if channel_id:
        channel = guild.get_channel(channel_id)
        if channel:
            await channel.send(message)


@bot.event
async def on_ready():
    print(f"Don JR ist online als {bot.user} (ID: {bot.user.id})")


@bot.event
async def on_member_join(member):
    cfg = guild_config(member.guild.id)
    welcome_id = cfg.get("welcome_channel")
    if welcome_id:
        channel = member.guild.get_channel(welcome_id)
        if channel:
            embed = discord.Embed(
                title="Willkommen!",
                description=f"Hey {member.mention}, willkommen auf **{member.guild.name}**!",
                color=discord.Color.blurple()
            )
            embed.set_thumbnail(url=member.display_avatar.url)
            await channel.send(embed=embed)
    await send_log(member.guild, f"📥 {member} ist dem Server beigetreten.")


@bot.event
async def on_member_remove(member):
    await send_log(member.guild, f"📤 {member} hat den Server verlassen.")


@bot.event
async def on_message(message):
    if message.author.bot or message.guild is None:
        return
    await bot.process_commands(message)


@bot.command(name="help")
async def help_command(ctx):
    embed = discord.Embed(
        title="Don JR – Befehle",
        description="Mein aktuelles Grundpaket. Alle Befehle beginnen mit `!`.",
        color=discord.Color.blurple()
    )
    embed.add_field(name="Allgemein", value="`!ping` – Bot-Latenz\n`!serverinfo` – Serverinfos\n`!userinfo [@User]` – Nutzerinfos", inline=False)
    embed.add_field(name="Moderation", value="`!clear <Anzahl>` – Nachrichten löschen\n`!kick @User [Grund]`\n`!ban @User [Grund]`\n`!timeout @User <Minuten> [Grund]`", inline=False)
    embed.add_field(name="Einrichtung (Admin)", value="`!setwelcome #Kanal` – Willkommenskanal\n`!setlogs #Kanal` – Log-Kanal", inline=False)
    await ctx.send(embed=embed)


@bot.command()
async def ping(ctx):
    await ctx.send(f"🏓 Pong! `{round(bot.latency * 1000)} ms`")


@bot.command()
async def serverinfo(ctx):
    g = ctx.guild
    embed = discord.Embed(title=g.name, color=discord.Color.blurple())
    if g.icon:
        embed.set_thumbnail(url=g.icon.url)
    embed.add_field(name="Mitglieder", value=str(g.member_count or "unbekannt"))
    embed.add_field(name="Server-ID", value=str(g.id))
    embed.add_field(name="Erstellt am", value=discord.utils.format_dt(g.created_at, "D"))
    await ctx.send(embed=embed)


@bot.command()
async def userinfo(ctx, member: discord.Member = None):
    member = member or ctx.author
    embed = discord.Embed(title=f"Info: {member}", color=discord.Color.blurple())
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name="Nutzer-ID", value=str(member.id), inline=False)
    embed.add_field(name="Beigetreten", value=discord.utils.format_dt(member.joined_at, "D") if member.joined_at else "Unbekannt")
    embed.add_field(name="Discord-Konto", value=discord.utils.format_dt(member.created_at, "D"))
    await ctx.send(embed=embed)


@bot.command()
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int):
    if amount < 1 or amount > 100:
        return await ctx.reply("Bitte eine Zahl zwischen 1 und 100 angeben.")
    deleted = await ctx.channel.purge(limit=amount + 1)
    await ctx.send(f"🧹 {len(deleted) - 1} Nachrichten gelöscht.", delete_after=5)
    await send_log(ctx.guild, f"🧹 {ctx.author} hat {len(deleted) - 1} Nachrichten in {ctx.channel.mention} gelöscht.")


@bot.command()
@commands.has_permissions(kick_members=True)
async def kick(ctx, member: discord.Member, *, reason="Kein Grund angegeben"):
    if member == ctx.author or member == bot.user:
        return await ctx.reply("Diese Person kann ich nicht kicken.")
    await member.kick(reason=f"{ctx.author}: {reason}")
    await ctx.send(f"👢 {member} wurde gekickt. Grund: {reason}")
    await send_log(ctx.guild, f"👢 {member} wurde von {ctx.author} gekickt. Grund: {reason}")


@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, *, reason="Kein Grund angegeben"):
    if member == ctx.author or member == bot.user:
        return await ctx.reply("Diese Person kann ich nicht bannen.")
    await member.ban(reason=f"{ctx.author}: {reason}")
    await ctx.send(f"🔨 {member} wurde gebannt. Grund: {reason}")
    await send_log(ctx.guild, f"🔨 {member} wurde von {ctx.author} gebannt. Grund: {reason}")


@bot.command()
@commands.has_permissions(moderate_members=True)
async def timeout(ctx, member: discord.Member, minutes: int, *, reason="Kein Grund angegeben"):
    if minutes < 1 or minutes > 40320:
        return await ctx.reply("Bitte 1 bis 40320 Minuten angeben.")
    await member.timeout(timedelta(minutes=minutes), reason=f"{ctx.author}: {reason}")
    await ctx.send(f"🔇 {member.mention} hat einen Timeout für {minutes} Minuten erhalten.")
    await send_log(ctx.guild, f"🔇 {member} erhielt von {ctx.author} einen Timeout für {minutes} Minuten. Grund: {reason}")


@bot.command()
@commands.has_permissions(manage_guild=True)
async def setwelcome(ctx, channel: discord.TextChannel):
    data = load_config()
    cfg = data.setdefault(str(ctx.guild.id), {})
    cfg["welcome_channel"] = channel.id
    save_config(data)
    await ctx.send(f"✅ Willkommensnachrichten gehen ab jetzt in {channel.mention}.")


@bot.command()
@commands.has_permissions(manage_guild=True)
async def setlogs(ctx, channel: discord.TextChannel):
    data = load_config()
    cfg = data.setdefault(str(ctx.guild.id), {})
    cfg["log_channel"] = channel.id
    save_config(data)
    await ctx.send(f"✅ Server-Logs gehen ab jetzt in {channel.mention}.")


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.reply("❌ Dafür fehlen dir die nötigen Discord-Berechtigungen.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.reply("❌ Es fehlt eine Angabe. Nutze `!help`.")
    elif isinstance(error, commands.BadArgument):
        await ctx.reply("❌ Ich konnte die Angabe nicht erkennen. Prüfe Erwähnung/Zahl und nutze `!help`.")
    elif isinstance(error, commands.CommandNotFound):
        return
    else:
        print(f"Fehler bei einem Befehl: {error}")
        await ctx.reply("⚠️ Da ist etwas schiefgelaufen. Bitte prüfe die Bot-Konsole.")


token = os.getenv("DISCORD_TOKEN")
if not token:
    raise RuntimeError("DISCORD_TOKEN fehlt. Lege ihn als Secret/Umgebungsvariable an.")
bot.run(token)
