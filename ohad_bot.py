import asyncio

import discord as d
from discord.ext import commands
import json
import os
import datetime
import random
import asyncpg
from discord_components import *
from discord.ext.commands import has_permissions, CheckFailure

client = commands.Bot(command_prefix='$', intents=d.Intents.all())
ch1 = ["Rock", "Paper", "Scissors"]


async def create_db_pool():
    client.db = await asyncpg.create_pool(database="coins_ohad", user="postgres", password="yv123#$#")
    print("Connected")


@client.event
async def on_ready():
    DiscordComponents(client)
    print(f'I am online as {client.user}')


@client.command(aliases=['bal', 'Bal', f'BAL', 'Balance', 'BALANCE'])
@commands.cooldown(1, 5, commands.BucketType.user)
async def balance(ctx, user: d.Member = None):
    if user is None:
        user = ctx.author
    await open_account(user)
    wallet_amt, bank_amt = await bank_update(user)
    em = d.Embed(
        title=f"{user.name}'s balance", description=f'**Wallet: {wallet_amt}**\n'
                                                    f'**Bank: {bank_amt}**',
        colour=d.Colour.blue(), timestamp=datetime.datetime.utcnow())
    await ctx.send(embed=em)


@client.command()
@commands.cooldown(1, 30, commands.BucketType.user)
async def beg(ctx):
    await open_account(ctx.author)


    earnings = random.randint(0, 100)

    if earnings > 0:
        await ctx.send(f"**Someone gave you {earnings} coins!**")
    else:
        await ctx.send("**You got nothing lol**")

    await bank_update(ctx.author, earnings)
    return True


@client.command(aliases=['with'])
@commands.cooldown(1, 5, commands.BucketType.user)
async def withdraw(ctx, amount=None):

    await open_account(ctx.author)
    bal, bal_2 = await bank_update(ctx.author)

    if amount is None:
        await ctx.send('**Please enter the amount of the money you want to withdraw.**')
        return
    if amount == 'max' or amount == 'all':
        amount = bal_2
    try:
        amount = int(amount)
    except:
        await ctx.send('**The amount must be an integer!**')
        return
    if amount > bal_2:
        await ctx.send("**You don't have that amount of money in your bank.**")
        return
    if amount < 0:
        await ctx.send('**The amount must be positive!**')
        return
    elif amount == 0:
        await ctx.send('**The amount must be bigger than zero.**')
        return
    await bank_update(ctx.author, amount)
    bal, bal_2 = await bank_update(ctx.author, -1 * amount, 'bank')
    bank_amt = bal_2
    if amount == 1:
        await ctx.send(
            f'**{ctx.author.mention} you withdrew {amount} coin, you currently have {bank_amt} coins in your bank '
            f'balance.**')
    elif amount > 1:
        await ctx.send(
            f'**{ctx.author.mention} you withdrew {amount} coins, you currently have {bank_amt} coins in your bank '
            f'balance.**')


@client.command(aliases=['dep'])
@commands.cooldown(1, 5, commands.BucketType.user)
async def deposit(ctx, amount=None):
    await open_account(ctx.author)
    bal, bal_2 = await bank_update(ctx.author)

    if amount is None:
        await ctx.send('**Please enter the amount of the money you want to deposit.**')
        return
    if amount == 'max' or amount == 'all':
        amount = bal
    try:
        amount = int(amount)
    except:
        await ctx.send('**The amount must be an integer!**')
        return
    if amount > bal:
        await ctx.send("**You don't have that amount of money in your wallet.**")
        return
    if amount < 0:
        await ctx.send('**The amount must be positive!**')
        return
    elif amount == 0:
        await ctx.send('**The amount must be bigger than zero.**')
        return
    await bank_update(ctx.author, amount, 'bank')
    bal,bal_2 = await bank_update(ctx.author, -1 * amount)
    wallet_amt = bal
    if amount == 1:
        await ctx.send(
            f'**{ctx.author.mention} you deposited {amount} coin, you currently have {wallet_amt} coins in your '
            f'wallet.**')
    elif amount > 1:
        await ctx.send(
            f'**{ctx.author.mention} you deposited {amount} coins, you currently have {wallet_amt} coins in your '
            f'wallet.**')


@client.command(aliases=['give'])
@commands.cooldown(1, 5, commands.BucketType.user)
async def send_coins(ctx, member: d.Member = None, amount=None):
    await open_account(ctx.author)
    await open_account(member)
    if member is None:
        await ctx.send('**Please enter the member you wanna give the money to him.**')
        return
    if amount == 'max' or amount == 'all':
        amount, amount_2 = await bank_update(ctx.author)
    elif member == ctx.author:
        await ctx.send('**There you go, you gave the money to yourself.**')
        return

    if amount is None:
        await ctx.send(f'**Please enter the amount of the money you want to give {member.name}.**')
        return

    bal, bal_2 = await bank_update(ctx.author)
    try:
        amount = int(amount)
    except:
        await ctx.send('**The amount must be an integer!**')
        return
    if amount > bal:
        await ctx.send("**You don't have that amount of money in your wallet.**")
        return
    if amount < 0:
        await ctx.send('**The amount must be positive!**')
        return
    elif amount == 0:
        await ctx.send('**The amount must be bigger than zero.**')
        return



    if amount == 1:
        bal, bal_2 = await bank_update(member, amount)
        money = -1 * amount
        await bank_update(ctx.author, money, 'wallet')
        await ctx.send(
            f'**{ctx.author.mention} you gave {amount} coin to {member.name}, {member.mention} currently have in his '
            f'wallet {bal} coins.**')
    elif amount > 1:
        bal, bal_2 = await bank_update(member, amount)
        money = -1 * amount
        await bank_update(ctx.author, money, 'wallet')
        await ctx.send(
            f'**{ctx.author.mention} you gave {amount} coins to {member.name}, {member.mention} currently have in his wallet {bal} coins.**')


@client.command(aliases=['slot'])
@commands.cooldown(1, 10, commands.BucketType.user)
async def slots(ctx, amount=None):
    await open_account(ctx.author)
    bal, bal_2 = await bank_update(ctx.author)
    if amount is None:
        await ctx.send('**Please enter the amount of the money you want to gamble.**')
        return
    if amount == 'max' or amount == 'all':
        amount, amount_2 = await bank_update(ctx.author)

    try:
        amount = int(amount)
    except:
        await ctx.send('**The amount must be an integer!**')
        return
    if amount > bal:
        await ctx.send("**You don't have that amount of money in your wallet.**")
        return
    if amount < 0:
        await ctx.send('**The amount must be positive!**')
        return
    elif amount == 0:
        await ctx.send('**The amount must be bigger than zero.**')
        return
    if amount < 50:
        await ctx.send('**You have to gamble at least 50 coins.**')
        return
    final = []
    for i in range(3):
        a = random.choice(['🎰', '🎰', '🍒', '🍒', '🍒', '🍊', '🍊', '🍊'])
        final.append(a)
    winning_embed = d.Embed(
        title='**You won!**', description=f'{final[0]} {final[1]} {final[2]}\n\n'
                                          f'**You won {amount} coins**',
        colour=d.Colour.green()
    )
    loser_embed = d.Embed(
        title='**You lost.**', description=f'{final[0]} {final[1]} {final[2]}\n\n'
                                           f'**You lost {amount} coins**',
        colour=d.Colour.red()
    )
    if final[0] == final[1] == final[2] == '🎰':
        amount = 3 * amount
        super_winning_embed = d.Embed(
            title='**You won!**', description=f'{final[0]} {final[1]} {final[2]}\n\n'
                                              f'**You won {amount} coins**',
            colour=d.Colour.green()
        )

        await ctx.send(embed=super_winning_embed)
        await bank_update(ctx.author, amount)
    elif final[0] == final[1] == final[2] == '🍒':
        await bank_update(ctx.author, amount)
        await ctx.send(embed=winning_embed)
    elif final[0] == final[1] == final[2] == '🍊':
        await bank_update(ctx.author, amount)
        await ctx.send(embed=winning_embed)
    else:
        await bank_update(ctx.author, -1 * amount)
        await ctx.send(embed=loser_embed)


@client.command()
@commands.cooldown(1, 3600, commands.BucketType.user)
async def rob(ctx, member: d.Member = None):
    if member is None:
        await ctx.send('**Please enter the member you wanna rob.**')
        return
    if member.id == 726838684648865833:
        await ctx.send("**I won't help you to rob my dad!**")
        return
    elif member == ctx.author:
        await ctx.send('**Someone robbed you and he got all of your money! Go after him!!**')
        return
    await open_account(ctx.author)
    await open_account(member)

    bal, bal_2 = await bank_update(member)
    bal_author, bal_author_2 = await bank_update(ctx.author)
    if bal < 100:
        await ctx.send("**He isn't worthy rob someone else.**")
        return
    if bal_author < 100:
        await ctx.send(f"**{ctx.author.mention} You Need To Have In Your Wallet At Least 100"
                       f" Coins In Order To Rob Someone.**")
        return
    earnings = random.randint(-1 * bal_author, bal)
    if earnings > 0:
        await ctx.send(f'**You robbed {member.mention} and you earned {earnings} coins** 🤑')
    elif earnings < 0:
        await ctx.send(
            f'**You tried to rob {member.mention} but you were caught and you were fined for {earnings * -1} coins**')
    else:
        await ctx.send(
            f'**You were caught while you were robbing {member.mention}. You managed to escape but you left the money '
            f'behind so you got nothing.**')
    await bank_update(ctx.author, earnings)
    await bank_update(member, -1 * earnings)


async def open_account(user):
    bal = await client.db.fetch("SELECT wallet_coins FROM user_coins WHERE user_id = $1", user.id)
    if bal == []:
        await client.db.execute("INSERT INTO user_coins(user_id) VALUES ($1)", user.id)
    else:
        return True


@client.command()
@commands.cooldown(1, 86400, commands.BucketType.user)
async def daily(ctx):
    await open_account(ctx.author)
    await bank_update(ctx.author, 300)
    daily_embed = d.Embed(
        title='**Daily reward**', description=f'**Here is your daily reward {ctx.author.mention}.\n'
                                              f'300 coins were added to your wallet**',
        colour=d.Colour.green(), timestamp=datetime.datetime.utcnow()
    )
    daily_embed.set_author(name=ctx.author.name, icon_url=ctx.author.avatar_url)
    await ctx.send(embed=daily_embed)


@client.command()
@commands.cooldown(1, 3600, commands.BucketType.user)
async def work(ctx):
    await open_account(ctx.author)
    rand_num = random.randint(50, 350)
    await bank_update(ctx.author, rand_num)
    work_embed = d.Embed(
        title='**Great job!**', description=f'Your salary is {rand_num} coins.',
        colour=d.Colour.green(), timestamp=datetime.datetime.utcnow()
    )
    work_embed.set_author(name=ctx.author.name, icon_url=ctx.author.avatar_url)
    await ctx.send(embed=work_embed)




client.remove_command('help')


@client.command()
async def help(ctx):
    help_embed = d.Embed(
        title='Commands:',
        description='__**bal**__\n\n'
                    '`Shows the amount of money in your wallet and in your bank.`\n\n'
                    '__**with [amount]**__\n\n'
                    '`Transfers [amount] money from your bank to your wallet`\n\n'
                    '__**dep [amount]**__\n\n'
                    '`Transfers [amount] money from your wallet to your bank`\n\n'
                    '__**daily**__\n\n'
                    '`Gives you 1000 coins per day`\n\n'
                    '__**work**__\n\n'
                    '`You can use this command command to get a random amount of money`\n\n'
                    '__**rob [member]**__\n\n'
                    '`Robs a member according to your choice`\n\n'
                    '__**beg**__\n\n'
                    '`Gives you a random amount of money(this will always be small amount)`\n\n'
                    '__**slots [amount]**__\n\n'
                    '`Slots machine, you can gmable any amount of money from 50+`\n\n'
                    '__**rps [amount]**__\n\n'
                    '`Rock Paper Scissors game against the bot. You can gamble as much money as you want!`\n\n'
                    '__**give <member> [amount]**__\n\n'
                    '`Gives to the member you chose the amount of money you chose`\n\n'
                    '__**add <member> (amount)**__\n\n'
                    '`Adds an amount to the member you choose`\n\n'
                    '__**remove <member> [amount]**__\n\n'
                    '`Removes an amount from the member you choose`\n\n',
        colour=d.Colour.blue()
    )
    await ctx.send(embed=help_embed)


@client.command(aliases=['addcoins'])
@has_permissions(administrator=True)
@commands.cooldown(1, 5, commands.BucketType.user)
async def add(ctx, member: d.Member = None, amount=None):
    if member is None:
        await ctx.send('**Please enter the member you wanna add the money to him.**')
        return
    await open_account(ctx.author)
    await open_account(member)
    if amount is None:
        await ctx.send(f'**Please enter the amount of the money you want to add {member.name}.**')
        return

    try:
        amount = int(amount)
    except:
        await ctx.send('**The amount must be an integer!**')
        return
    if amount < 0:
        await ctx.send('**The amount must be positive!**')
        return
    elif amount == 0:
        await ctx.send('**The amount must be bigger than zero.**')
        return
    wallet_amt, bank_amt = await bank_update(member, amount)
    if amount == 1:
        await ctx.send(
            f'**{ctx.author.mention} you added {amount} coin to {member.name}, {member.mention} currently have in his wallet {wallet_amt} coins.**')
    elif amount > 1:
        await ctx.send(
            f'**{ctx.author.mention} added {amount} coins to {member.name}, {member.mention} currently have in his wallet {wallet_amt} coins.**')


@client.command(aliases=['removecoins'])
@has_permissions(administrator=True)
@commands.cooldown(1, 5, commands.BucketType.user)
async def remove(ctx, member: d.Member = None, amount=None):
    if member is None:
        await ctx.send('**Please enter the member you wanna remove the money from.**')
        return
    await open_account(ctx.author)
    await open_account(member)
    bal = await bank_update(member)
    if amount is None:
        await ctx.send(f'**Please enter the amount of the money you want to remove from {member.name}.**')
        return
    try:
        amount = int(amount)
    except:
        await ctx.send('**The amount must be an integer!**')
        return
    if amount < 0:
        await ctx.send('**The amount must be positive!**')
        return
    elif amount == 0:
        await ctx.send('**The amount must be bigger than zero.**')
        return
    elif bal - amount < 0:
        await ctx.send(f"**This is too much. {member.name} doesn't have that amount.**")
        return

    wallet_amt, bank_amt = await bank_update(member, -1 * amount)
    if amount == 1:
        await ctx.send(
            f'**{ctx.author.mention} removed {amount} coin from {member.name}, {member.mention} currently have in his wallet {wallet_amt} coins.**')
    elif amount > 1:
        await ctx.send(
            f'**{ctx.author.mention} removed {amount} coins from {member.name}, {member.mention} currently have in his wallet {wallet_amt} coins.**')


@client.command(aliases=['resetcoins'])
@has_permissions(administrator=True)
@commands.cooldown(1, 5, commands.BucketType.user)
async def reset(ctx, member: d.Member = None):
    if member is None:
        await ctx.send('**Please enter the member you want to reset his money.**')
        return
    await open_account(ctx.author)
    await open_account(member)
    wallet_amt, bank_amt = await bank_update(member)

    if wallet_amt != 0 or bank_amt != 0:
        await bank_update(member, -1 * wallet_amt)
        await bank_update(member, -1 * bank_amt, 'bank')
        await ctx.send(
            f'**{ctx.author.mention} reseted {member.name} balance.**')
    else:
        await ctx.send('The member you mentioned already has 0 coins in his balance')


async def bank_update(user, change=0, mode='wallet'):
    if mode == "wallet":
        coins = await client.db.fetch("SELECT wallet_coins FROM user_coins WHERE user_id = $1", user.id)
        bal = coins[0][0] + change
        await client.db.execute("UPDATE user_coins SET wallet_coins = $1 WHERE user_id = $2", bal, user.id)
    elif mode == "bank":
        bank_coins = await client.db.fetch("SELECT bank_coins FROM user_coins WHERE user_id = $1", user.id)
        bal_2 = bank_coins[0][0]+change
        await client.db.execute("UPDATE user_coins SET bank_coins = $1 WHERE user_id = $2", bal_2, user.id)


    bank_coins = await client.db.fetch("SELECT bank_coins FROM user_coins WHERE user_id = $1", user.id)
    bal_2 = bank_coins[0][0]
    coins = await client.db.fetch("SELECT wallet_coins FROM user_coins WHERE user_id = $1", user.id)
    bal = coins[0][0]
    await client.db.execute("UPDATE user_coins SET total_coins = $1 WHERE user_id = $2", bal + bal_2, user.id)
    return bal, bal_2


@beg.error
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        new_embed = d.Embed(title="You are on cool down.",
                            description=f"`Please wait {error.retry_after:,.0f} seconds`", colour=d.Colour.red(),
                            timestamp=datetime.datetime.utcnow())
        await ctx.channel.send(embed=new_embed)


@slots.error
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        new_embed = d.Embed(title=f"You are on cool down.",
                            description=f"`Chill bro you'll lose all of your money, please wait {error.retry_after:,.0f} seconds`",
                            colour=d.Colour.red(),
                            timestamp=datetime.datetime.utcnow())
        await ctx.channel.send(embed=new_embed)


@daily.error
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        new_embed = d.Embed(title=f"You are on cool down.",
                            description=f"`Please wait a day from the last time you got your daily reward`",
                            colour=d.Colour.red(),
                            timestamp=datetime.datetime.utcnow())
        await ctx.channel.send(embed=new_embed)


@rob.error
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        new_embed = d.Embed(title=f"You are on cool down.",
                            description=f"`Please wait an hour from the last time you robbed your friend`",
                            colour=d.Colour.red(),
                            timestamp=datetime.datetime.utcnow())
        await ctx.channel.send(embed=new_embed)


@send_coins.error
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        new_embed = d.Embed(title=f"You are on cool down.",
                            description=f"`Please wait {error.retry_after:,.0f} seconds`", colour=d.Colour.red(),
                            timestamp=datetime.datetime.utcnow())
        await ctx.channel.send(embed=new_embed)


@withdraw.error
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        new_embed = d.Embed(title=f"You are on cool down.",
                            description=f"`Please wait {error.retry_after:,.0f} seconds`", colour=d.Colour.red(),
                            timestamp=datetime.datetime.utcnow())
        await ctx.channel.send(embed=new_embed)


@balance.error
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        new_embed = d.Embed(title="You are on cool down.",
                            description=f"`Please wait {error.retry_after:,.0f} seconds`", colour=d.Colour.red(),
                            timestamp=datetime.datetime.utcnow())
        await ctx.channel.send(embed=new_embed)


@deposit.error
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        new_embed = d.Embed(title="You are on cool down.",
                            description=f"`Please wait {error.retry_after:,.0f} seconds`", colour=d.Colour.red(),
                            timestamp=datetime.datetime.utcnow())
        await ctx.channel.send(embed=new_embed)


@add.error
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        new_embed = d.Embed(title="You are on cool down.",
                            description=f"`Please wait {error.retry_after:,.0f} seconds`", colour=d.Colour.red(),
                            timestamp=datetime.datetime.utcnow())
        await ctx.channel.send(embed=new_embed)


@remove.error
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        new_embed = d.Embed(title="You are on cool down.",
                            description=f"`Please wait {error.retry_after:,.0f} seconds`", colour=d.Colour.red(),
                            timestamp=datetime.datetime.utcnow())
        await ctx.channel.send(embed=new_embed)


@remove.error
async def remove_error(error, ctx):
    if isinstance(error, CheckFailure):
        await ctx.send("**You don't have permission to do that!**")


@add.error
async def remove_error(error, ctx):
    if isinstance(error, CheckFailure):
        await ctx.send("**You don't have permission to do that!**")


@work.error
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        new_embed = d.Embed(title=f"You are on cool down.",
                            description=f"`Please wait an hour from the last time you worked`", colour=d.Colour.red(),
                            timestamp=datetime.datetime.utcnow())
        await ctx.channel.send(embed=new_embed)


@client.command()
async def rps(ctx, amount=None):
    await open_account(ctx.author)
    bal, bal_2 = await bank_update(ctx.author)
    if amount == 'max' or amount == 'all':
        amount = bal
    try:
        amount = int(amount)
    except:
        await ctx.send('**Amount Must Be an Integer!**')
        return
    if amount is None:
        await ctx.send('**Please Specify an amount to gamble.**')
        return
    if amount == 0:
        await ctx.send('**Amount Must Be Bigger Than Zero.**')
        return
    if amount < 0:
        await ctx.send('**Amount Must Be Positive!**')
        return
    if bal < amount:
        await ctx.send("**You Don't have that amount of money in your wallet.**")
        return

    comp = random.choice(ch1)
    yet = d.Embed(title=f"{ctx.author.display_name}'s Rock Paper Scissors Game!",
                  description=f"**You haven't clicked on any button yet!**", colour=d.Colour.blue())
    lost = d.Embed(title=f"**{ctx.author.display_name}, You Lost!**",
                   description=f"**You have Lost {amount} coins! {client.user} chose {comp}.**", colour=d.Colour.red())
    win = d.Embed(title=f"**{ctx.author.display_name}, You Won!**",
                  description=f"**You have Won {amount} coins! {client.user} chose {comp}.**", colour=d.Colour.green())
    tie = d.Embed(title=f"**{ctx.author.display_name}, You Are In a Tie With The bot!**",
                  description=f"**Tie! You and {client.user} chose {comp}**", colour=d.Colour.blue())
    too_late = d.Embed(title=f"**{ctx.author.display_name}, You didn't click on time!**", description=f"**Timed Out!**",
                       colour=d.Colour.red())
    m = await ctx.send(embed=yet, components=[
        [Button(style=1, label='Rock'), Button(style=3, label='Paper'), Button(style=4, label='Scissors')]])

    def check(res):
        return ctx.author == res.user and res.channel == ctx.channel

    try:
        res = await client.wait_for("button_click", check=check, timeout=60)
        player = res.component.label
    except asyncio.TimeoutError:
        await m.edit(embed=too_late, components=[])
        return
    try:
        if player == comp:
            await m.edit(embed=tie, components=[])
        if player == 'Rock' and comp == 'Paper':
            await m.edit(embed=lost, components=[])
            await bank_update(ctx.author, -1 * amount)
        if player == 'Rock' and comp == 'Scissors':
            await m.edit(embed=win, components=[])
            await bank_update(ctx.author, amount)
        if player == 'Paper' and comp == 'Scissors':
            await m.edit(embed=lost, components=[])
            await bank_update(ctx.author, -1 * amount)
        if player == 'Paper' and comp == 'Rock':
            await m.edit(embed=win, components=[])
            await bank_update(ctx.author, amount)
        if player == 'Scissors' and comp == 'Rock':
            await m.edit(embed=lost, components=[])
            await bank_update(ctx.author, -1 * amount)
        if player == 'Scissors' and comp == 'Paper':
            await m.edit(embed=win, components=[])
            await bank_update(ctx.author, amount)
    except:
        pass

@client.command()
async def top(ctx, x=10):
    x = int(x)
    top_coins = await client.db.fetch("SELECT total_coins FROM user_coins ORDER BY total_coins DESC LIMIT $1", x)
    top_users = await client.db.fetch("SELECT user_id FROM user_coins ORDER BY total_coins DESC LIMIT $1", x)
    top_embed = d.Embed(title=f"Top {x} Users In {ctx.guild.name} Server", colour=d.Colour.gold())
    inx = 0
    for user_top in top_users:
        user = await client.fetch_user(user_top[0])
        coins_amt = await client.db.fetch("SELECT total_coins FROM user_coins WHERE user_id = $1", user_top[0])
        top_embed.add_field(name=f'{inx+1}. {user}',
                            value=f"{coins_amt[0][0]} Coins",
                            inline=False)
        inx += 1
        if inx == x:
                break
    await ctx.send(embed=top_embed)


client.loop.run_until_complete(create_db_pool())
client.run("ODcwMjExODIwMDA5NDM1MTc4.YQJd6Q.DPlwbYQ0wSozpjFEAIGjxyh5dEk")
