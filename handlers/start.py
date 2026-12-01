from aiogram import Router,F
from aiogram.filters import CommandStart,Command
from aiogram.types import Message,CallbackQuery,InlineKeyboardMarkup,InlineKeyboardButton
from languages.strings import t
from handlers.menu import main_menu
from services.subscriptions import subscription_markup
router=Router()
@router.message(CommandStart())
async def start(m:Message,db,bot):
    u=await db.user(m.from_user)
    if u['banned']: return await m.answer(t(u['lang'],'banned'))
    if not u['lang']:
        kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='🇺🇿 O‘zbekcha',callback_data='lang_uz'),InlineKeyboardButton(text='🇷🇺 Русский',callback_data='lang_ru'),InlineKeyboardButton(text='🇬🇧 English',callback_data='lang_en')]])
        return await m.answer('Tilni tanlang / Choose language / Выберите язык:',reply_markup=kb)
    missing,kb=await subscription_markup(bot,db,m.from_user.id,u['lang'])
    if missing:return await m.answer(t(u['lang'],'sub_required'),reply_markup=kb)
    await m.answer(t(u['lang'],'welcome'),reply_markup=main_menu(u['lang']))
@router.callback_query(F.data.startswith('lang_'))
async def language(c:CallbackQuery,db,bot):
    lang=c.data.split('_')[1]; await db.execute('UPDATE users SET lang=? WHERE id=?',(lang,c.from_user.id)); await c.answer()
    missing,kb=await subscription_markup(bot,db,c.from_user.id,lang)
    if missing: return await c.message.answer(t(lang,'sub_required'),reply_markup=kb)
    await c.message.answer(t(lang,'welcome'),reply_markup=main_menu(lang))
@router.callback_query(F.data=='check_sub')
async def check(c:CallbackQuery,db,bot):
    u=await db.user(c.from_user); missing,kb=await subscription_markup(bot,db,c.from_user.id,u['lang'])
    if missing: await c.answer(t(u['lang'],'sub_missing'),show_alert=True); await c.message.edit_reply_markup(reply_markup=kb)
    else: await c.answer(t(u['lang'],'sub_ok')); await c.message.answer(t(u['lang'],'welcome'),reply_markup=main_menu(u['lang']))
@router.message(Command('menu'))
async def menu(m:Message,db):
    u=await db.user(m.from_user); await m.answer(t(u['lang'],'menu'),reply_markup=main_menu(u['lang']))
