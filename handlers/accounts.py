from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
router = Router()

@router.message(Command('connectaccount'))
async def connect_account(m: Message, account_manager):
    if not account_manager.configured:
        return await account_manager.begin_qr(m.bot,m.from_user.id,m.chat.id)
    kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Roziman, davom etish',callback_data='account_consent_yes'),InlineKeyboardButton(text='Bekor qilish',callback_data='account_consent_no')]])
    await m.answer('DIQQAT: QR tasdiqlangandan so‘ng ZWEHELP serveri sizning Telegram akkauntingiz uchun avtorizatsiyalangan sessiyani saqlaydi. Server operatori ushbu sessiyaga texnik kirish imkoniga ega bo‘lishi mumkin. AutoReply yoqilsa, ulangan akkaunt shaxsiy chatlardagi kiruvchi xabarlarni ko‘rib, siz belgilagan javobni yuboradi. Faqat o‘zingizga tegishli akkauntni ulang. Login kodi yoki 2FA parolini botga yubormang. Davom etasizmi?',reply_markup=kb)

@router.callback_query(F.data=='account_consent_yes')
async def consent_yes(c: CallbackQuery, account_manager, db):
    await c.answer()
    await db.set_setting(c.from_user.id,'account_link_consent','yes')
    await c.message.edit_reply_markup(reply_markup=None)
    await account_manager.begin_qr(c.bot,c.from_user.id,c.message.chat.id)

@router.callback_query(F.data=='account_consent_no')
async def consent_no(c: CallbackQuery):
    await c.answer('Ulash bekor qilindi.')
    await c.message.edit_reply_markup(reply_markup=None)

@router.message(Command('accounts'))
async def list_accounts(m: Message, account_manager):
    rows = await account_manager.list_accounts(m.from_user.id)
    if not rows: return await m.answer('Ulangan akkauntlar yo‘q. Ulash uchun /connectaccount yuboring.')
    text = ['Ulangan akkauntlar:']
    for r in rows:
        text.append(f"ID: {r['id']} | @{r['username'] or 'username yo‘q'} | {r['phone_masked'] or 'telefon yashirilgan'} | {'faol' if r['is_active'] else 'o‘chiq'}")
    text.append('\nO‘chirish: /disconnectaccount ID')
    await m.answer('\n'.join(text))

@router.message(Command('disconnectaccount'))
async def disconnect_account(m: Message, account_manager):
    p=(m.text or '').split()
    if len(p)!=2 or not p[1].isdigit(): return await m.answer('Format: /disconnectaccount ID')
    ok=await account_manager.disconnect_account(m.from_user.id,int(p[1]))
    await m.answer('Akkaunt uzildi va saqlangan sessiya o‘chirildi.' if ok else 'Bunday akkaunt topilmadi.')

@router.message(Command('autoreply'))
async def autoreply_control(m: Message, db, account_manager):
    p=(m.text or '').split()
    if len(p)!=3 or p[1] not in ('on','off') or not p[2].isdigit():
        return await m.answer('Format: /autoreply on ID yoki /autoreply off ID\nMatn: /autoreplytext ID | Javob matni')
    account_id=int(p[2]); row=await db.one('SELECT id FROM accounts WHERE id=? AND owner_id=?',(account_id,m.from_user.id))
    if not row: return await m.answer('Avval /accounts orqali akkaunt ID sini tekshiring.')
    await db.set_setting(m.from_user.id,f'autoreply:{account_id}:enabled','1' if p[1]=='on' else '0')
    await m.answer('AutoReply yoqildi. Har bir shaxsiy suhbatga 6 soatda ko‘pi bilan 1 javob yuboriladi.' if p[1]=='on' else 'AutoReply o‘chirildi.')

@router.message(Command('autoreplytext'))
async def autoreply_text(m: Message, db):
    raw=(m.text or '').partition(' ')[2]
    if '|' not in raw: return await m.answer('Format: /autoreplytext ID | Javob matni')
    left,body=raw.split('|',1)
    if not left.strip().isdigit() or not body.strip(): return await m.answer('ID va javob matnini to‘g‘ri kiriting.')
    account_id=int(left.strip()); row=await db.one('SELECT id FROM accounts WHERE id=? AND owner_id=?',(account_id,m.from_user.id))
    if not row: return await m.answer('Bu akkaunt sizga tegishli emas yoki topilmadi.')
    await db.set_setting(m.from_user.id,f'autoreply:{account_id}:text',body.strip()[:3000])
    await m.answer('AutoReply matni saqlandi.')

@router.message(Command('cancelconnect'))
async def cancel_connect(m: Message, account_manager):
    task = account_manager.pending.get(m.from_user.id)
    if not task or task.done(): return await m.answer('Faol ulash jarayoni yo‘q.')
    task.cancel()
    await m.answer('Akkaunt ulash bekor qilindi.')
