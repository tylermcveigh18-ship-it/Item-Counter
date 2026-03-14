from flask import Flask
from threading import Thread

app = Flask('')

@app.route('/')
def home():
    return "Bot is running!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()


import discord
from discord.ext import commands
import json
import os

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

DATA_FILE = "items.json"

def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def normalize_item(item: str):
    name = item.lower().strip()
    if name.endswith('s') and len(name) > 1:
        return name[:-1]
    return name

@bot.command()
async def add(ctx, item: str, amount: int):
    data = load_data()
    # Use ID as the key so data stays linked even if they change their name
    user_id = str(ctx.author.id)
    item_key = normalize_item(item)

    if user_id not in data:
        data[user_id] = {"name": ctx.author.display_name, "items": {}}

    # Update the stored display name in case they changed it recently
    data[user_id]["name"] = ctx.author.display_name

    current_count = data[user_id]["items"].get(item_key, 0)
    data[user_id]["items"][item_key] = current_count + amount

    save_data(data)
    await ctx.send(f"✔️ **{ctx.author.display_name}** added **{amount} {item_key.title()}(s)**")

@bot.command()
async def remove(ctx, item: str, amount: int):
    data = load_data()
    user_id = str(ctx.author.id)
    item_key = normalize_item(item)

    if user_id not in data or item_key not in data[user_id]["items"]:
        await ctx.send(f"❌ You don't have any **{item_key.title()}** recorded.")
        return

    data[user_id]["items"][item_key] -= amount
    if data[user_id]["items"][item_key] <= 0:
        del data[user_id]["items"][item_key]

    save_data(data)
    await ctx.send(f"➖ **{ctx.author.display_name}** removed **{amount} {item_key.title()}(s)**")

@bot.command()
async def itemcount(ctx, item: str = None):
    data = load_data()
    if not data:
        await ctx.send("The inventory is currently empty.")
        return

    if item:
        item_key = normalize_item(item)
        msg = f"## 📦 Item Report: {item_key.upper()}S\n"
        total = 0
        found = False

        for user_id, info in data.items():
            user_items = info.get("items", {})
            if item_key in user_items:
                msg += f"• **{info['name']}**: {user_items[item_key]}\n"
                total += user_items[item_key]
                found = True

        if not found:
            await ctx.send(f"No one has any {item_key.title()}s.")
            return

        msg += f"\n**Total Clan Stock:** {total}"
        await ctx.send(msg)

    else:
        msg = "# 🔥 **Premium Item Count** 🔥\n"
        all_items = {}

        for user_id, info in data.items():
            for item_name, count in info.get("items", {}).items():
                if item_name not in all_items:
                    all_items[item_name] = []
                all_items[item_name].append((info['name'], count))

        for item_name, contributors in all_items.items():
            msg += f"### {item_name.title()}s\n"
            for name, count in contributors:
                msg += f" {name}: {count}\n"

        await ctx.send(msg)

@bot.command()
async def clear(ctx, target=None):
    if target and target.lower() == "itemcounter":
        save_data({})
        await ctx.send("🚨 Item counter has been wiped.")
    else:
        await ctx.send("Usage: `#clear itemcounter`")
        
keep_alive()
token = os.environ.get("MTQ4MjI3MDMyNzYwOTM2NDU2MA.GEAgII.-TC2NV6hjp9Ca-bBZJ76YJbNyqSibOTlXNEArY")
if not token:
    raise ValueError("DISCORD_TOKEN environment variable is not set.")
bot.run(token)
