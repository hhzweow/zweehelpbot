from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from languages.strings import t

async def missing_channels(bot, db, uid):
    flag=await db.one("SELECT value FROM settings WHERE key='mandatory_sub'")
    if flag and flag['value']=='0': return []
    channels=await db.all('SELECT * FROM channels')
    missing=[]
    for ch in channels:
        try:
            member=await bot.get_chat_member(ch['chat'],uid)
            if member.status in ('left','kicked'): missing.append(ch)
        except Exception: missing.append(ch)
    return missing

async def subscription_markup(bot, db, uid, lang):
    missing=await missing_channels(bot,db,uid)
    rows=[[InlineKeyboardButton(text=f"📢 {c['chat']}",url=c['url'])] for c in missing]
    rows.append([InlineKeyboardButton(text=t(lang,'check_sub'),callback_data='check_sub')])
    return missing,InlineKeyboardMarkup(inline_keyboard=rows)
