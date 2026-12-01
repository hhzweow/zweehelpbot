import json
from aiogram import Router,F
from aiogram.filters import Command
from aiogram.types import Message,BufferedInputFile
from languages.strings import t
from handlers.menu import main_menu
from services.translator import translate
from services.backup import create_backup,restore_backup
router=Router(); AI_WAITING=set(); TRANSLATE_WAITING=set(); TEMPLATE_WAITING=set()

@router.message(Command('ai'))
async def ai_command(m:Message,db,ai):
    u=await db.user(m.from_user); prompt=(m.text or '').partition(' ')[2].strip()
    if not prompt: AI_WAITING.add(m.from_user.id); return await m.answer(t(u['lang'],'ask_ai'))
    await _answer_ai(m,db,ai,u['lang'],prompt)

async def _answer_ai(m,db,ai,lang,prompt):
    try:
        answer=await ai.ask(prompt,lang); await m.answer(answer); await db.count(m.from_user.id,'ai_requests')
    except Exception: await m.answer('AI xizmati bilan bog‘lanib bo‘lmadi. API kalit va limitlarni tekshiring.')


@router.message(Command('write'))
async def ai_writer(m:Message,db,ai):
    u=await db.user(m.from_user); raw=(m.text or '').partition(' ')[2].strip()
    if not raw:return await m.answer('Format: /write rasmiy | Guruh uchun e’lon matni')
    if '|' in raw: tone,task=[x.strip() for x in raw.split('|',1)]
    else: tone,task='do‘stona',raw
    prompt=f'Write a ready-to-use Telegram text. Tone: {tone}. Task: {task}. Do not invent facts. Return only the text.'
    await _answer_ai(m,db,ai,u['lang'],prompt)

@router.message(Command('mystats'))
async def my_stats(m:Message,db):
    rows=await db.all('SELECT key,value FROM counters WHERE user_id=?',(m.from_user.id,))
    await m.answer('Shaxsiy statistika:\n'+'\n'.join(f"{x['key']}: {x['value']}" for x in rows) if rows else 'Hozircha statistika yo‘q.')

@router.message(Command('translate'))
async def translate_command(m:Message,db):
    body=(m.text or '').partition(' ')[2].strip()
    if not body:
        TRANSLATE_WAITING.add(m.from_user.id)
        return await m.answer('Keyingi xabarni quyidagi ko‘rinishda yuboring: til kodi | matn. Masalan: ru | Assalomu alaykum')
    if '|' not in body: return await m.answer('Format: /translate ru | Assalomu alaykum')
    target,source=[x.strip() for x in body.split('|',1)]
    try:
        result=await translate(source,target); await m.answer(result); await db.count(m.from_user.id,'translations')
    except Exception: await m.answer('Tarjima xizmati ishlamadi. Internet yoki tashqi API holatini tekshiring.')

@router.message(Command('templates'))
async def templates(m:Message,db):
    rows=await db.all('SELECT name FROM templates WHERE user_id=? ORDER BY name',(m.from_user.id,))
    await m.answer(('Saqlangan shablonlar:\n'+'\n'.join('• '+x['name'] for x in rows)) if rows else 'Hozircha shablon yo‘q.')

@router.message(Command('deltemplate'))
async def deltemplate(m:Message,db):
    name=(m.text or '').partition(' ')[2].strip()
    if not name:return await m.answer('Format: /deltemplate Shablon_nomi')
    await db.execute('DELETE FROM templates WHERE user_id=? AND name=?',(m.from_user.id,name))
    await m.answer('O‘chirildi (agar shunday nomli shablon mavjud bo‘lsa).')

@router.message(Command('language'))
async def language_command(m:Message,db):
    lang=(m.text or '').partition(' ')[2].strip().lower()
    if lang not in ('uz','ru','en'):return await m.answer('Til: /language uz yoki /language ru yoki /language en')
    await db.execute('UPDATE users SET lang=? WHERE id=?',(lang,m.from_user.id)); await m.answer(t(lang,'saved'),reply_markup=main_menu(lang))

@router.message(Command('backup'))
async def backup(m:Message,db):
    payload=await create_backup(db,m.from_user.id)
    await m.answer_document(BufferedInputFile(payload.encode('utf-8'),filename='zwehelp_backup.json'),caption='ZWEHELP sozlamalar zaxirasi. Maxfiy login ma’lumotlari kiritilmaydi.')

@router.message(Command('use'))
async def use_template(m:Message,db):
    name=(m.text or '').partition(' ')[2].strip(); row=await db.one('SELECT body FROM templates WHERE user_id=? AND name=?',(m.from_user.id,name))
    await m.answer(row['body'] if row else 'Bunday shablon topilmadi.')

@router.message(F.document)
async def restore_document(m:Message,db,bot):
    doc=m.document
    if not doc.file_name or not doc.file_name.lower().endswith('.json') or doc.file_size>1_000_000:
        return await m.answer('Faqat 1 MB gacha bo‘lgan JSON backup faylini yuboring.')
    from io import BytesIO
    f=await bot.get_file(doc.file_id); stream=BytesIO(); await bot.download_file(f.file_path,stream)
    try:
        await restore_backup(db,m.from_user.id,stream.getvalue().decode('utf-8'),bot)
        await m.answer('Backup tiklandi. Mavjud ma’lumotlar bilan birlashtirildi.')
    except Exception: await m.answer('Backup noto‘g‘ri yoki buzilgan. Tiklash bajarilmadi.')

@router.message(F.voice)
async def voice_assistant(m:Message,db,bot,ai):
    if not ai.client:return await m.answer('AI Voice uchun OPENAI_API_KEY sozlanmagan.')
    try:
        from io import BytesIO
        f=await bot.get_file(m.voice.file_id); stream=BytesIO(); await bot.download_file(f.file_path,stream); stream.name='voice.ogg'; stream.seek(0)
        transcript=await ai.client.audio.transcriptions.create(model='whisper-1',file=stream)
        text=transcript.text.strip()
        if not text:return await m.answer('Ovozdan matn ajratib bo‘lmadi.')
        u=await db.user(m.from_user); answer=await ai.ask(text,u['lang'])
        await m.answer('🎙 Matn: '+text[:2000]+'\n\n🤖 AI: '+answer[:3000]); await db.count(m.from_user.id,'voice_requests')
    except Exception: await m.answer('Ovozli xabarni qayta ishlashda xatolik yuz berdi.')

@router.message(F.text)
async def feature_router(m:Message,db,ai):
    u=await db.user(m.from_user); lang=u['lang'] or 'uz'; text=(m.text or '').strip()
    if u['banned']: return await m.answer(t(lang,'banned'))
    if text==t(lang,'ai'): AI_WAITING.add(m.from_user.id); return await m.answer(t(lang,'ask_ai'))
    if text==t(lang,'translate'): TRANSLATE_WAITING.add(m.from_user.id); return await m.answer(t(lang,'ask_translate'))
    if text==t(lang,'templates'): return await templates(m,db)
    if text==t(lang,'plans'): return await m.answer(t(lang,'pro')+'\n\nFREE: avtomatik e’lonlarda bot imzosi. PRO: imzosiz xabarlar.\nTo‘lov va ulash: @suvorow1')
    if text==t(lang,'account'):
        return await m.answer('Telegram akkauntini QR orqali ulash: /connectaccount\n/cancelconnect — ulashni bekor qilish\nUlangan akkauntlar: /accounts\nAkkauntni uzish: /disconnectaccount ID\nQR kodni faqat o‘zingizning Telegram ilovangizda skaner qiling. Login kodi va 2FA parolini botga yubormang.')
    if text==t(lang,'automation'):
        return await m.answer('AutoReply boshqaruvi (akkaunt ID sini /accounts dan oling):\n/autoreply on ID — yoqish\n/autoreply off ID — o‘chirish\n/autoreplytext ID | Javob matni — matnni sozlash\nHar bir shaxsiy chatga 6 soatda ko‘pi bilan bitta avtomatik javob yuboriladi.')
    if text==t(lang,'groups'):
        return await m.answer('Guruh adminlari uchun:\n/welcome Xush kelibsiz, {name}! — Auto Welcome\n/stopwelcome — o‘chirish\n/announce 600 | E’lon matni — takroriy e’lon (kamida 10 daqiqa)\n/stopannounce — o‘chirish. Botga kerakli ruxsatlarni bering.')
    if text==t(lang,'settings'):
        return await m.answer('Sozlamalar:\n/language uz|ru|en — til\n/backup — zaxira nusxa\n/templates — shablonlar\n/deltemplate nom — o‘chirish\n/mystats — statistika')
    if text==t(lang,'stats'):
        rows=await db.all('SELECT key,value FROM counters WHERE user_id=?',(m.from_user.id,))
        return await m.answer('Statistika:\n'+'\n'.join(f"{x['key']}: {x['value']}" for x in rows) if rows else 'Hozircha statistika yo‘q.')
    if m.from_user.id in TRANSLATE_WAITING:
        TRANSLATE_WAITING.discard(m.from_user.id)
        if '|' not in text:return await m.answer('Format: til kodi | matn. Masalan: en | Salom')
        target,body=[x.strip() for x in text.split('|',1)]
        try: result=await translate(body,target); await m.answer(result); await db.count(m.from_user.id,'translations')
        except Exception: await m.answer('Tarjima xizmati ishlamadi. Internet/API holatini tekshiring.')
        return
    if text.startswith('/ai '): return await _answer_ai(m,db,ai,lang,text[4:].strip())
    if m.from_user.id in AI_WAITING:
        AI_WAITING.discard(m.from_user.id)
        return await _answer_ai(m,db,ai,lang,text)
    if '|' in text:
        name,body=[x.strip() for x in text.split('|',1)]
        if name and body:
            await db.execute('INSERT INTO templates(user_id,name,body) VALUES(?,?,?) ON CONFLICT(user_id,name) DO UPDATE SET body=excluded.body',(m.from_user.id,name[:80],body[:4000]))
            return await m.answer(t(lang,'template_saved'))
    await m.answer(t(lang,'unknown'),reply_markup=main_menu(lang))
