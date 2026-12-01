from aiogram import Router,F
from aiogram.types import Message
router=Router()
@router.message(F.new_chat_members)
async def welcome(m:Message,db):
    row=await db.one('SELECT config FROM automations WHERE kind="welcome" AND enabled=1 AND user_id=?',(m.chat.id,))
    if not row:return
    import json
    cfg={}
    try:
        cfg=json.loads(row['config']); template=cfg.get('text','Xush kelibsiz, {name}!'); owner=await db.one('SELECT plan FROM users WHERE id=?',(cfg.get('owner_id',0),))
    except Exception: template='Xush kelibsiz, {name}!'; owner=None
    for member in m.new_chat_members:
        suffix='' if owner and owner['plan']=='PRO' else '\n\n____________________________________________\n@zwehelpbot Orqali xabar yuborildi.\n@zwehelpbot Telegram Account yordamchi'
        await m.answer(template.replace('{name}',member.full_name[:100])+suffix)
        await db.count(cfg.get('owner_id',0),'welcome_sent')

@router.message(F.text.startswith('/welcome'))
async def setup_welcome(m:Message,db):
    if m.chat.type=='private': return
    if not m.from_user or not m.from_user.id: return
    try:
        member=await m.bot.get_chat_member(m.chat.id,m.from_user.id)
        if member.status not in ('administrator','creator'): return await m.answer('Faqat guruh adminlari sozlay oladi.')
    except Exception: return await m.answer('Admin huquqini tekshirib bo‘lmadi.')
    await db.execute('DELETE FROM automations WHERE user_id=? AND kind="welcome"',(m.chat.id,))
    text=(m.text or '').partition(' ')[2].strip() or 'Xush kelibsiz, {name}!'
    await db.execute('INSERT INTO automations(user_id,kind,config,enabled) VALUES(?,?,?,1)',(m.chat.id,'welcome',__import__('json').dumps({'text':text,'owner_id':m.from_user.id},ensure_ascii=False)))
    await m.answer('Auto Welcome yoqildi. Matnda {name} ishlatishingiz mumkin.')

@router.message(F.text.startswith('/announce'))
async def setup_announcement(m:Message,db):
    if m.chat.type=='private': return
    try:
        member=await m.bot.get_chat_member(m.chat.id,m.from_user.id)
        if member.status not in ('administrator','creator'): return await m.answer('Faqat guruh adminlari sozlay oladi.')
    except Exception: return await m.answer('Admin huquqini tekshirib bo‘lmadi.')
    raw=(m.text or '').partition(' ')[2]
    try:
        interval_s,body=raw.split('|',1); interval_s=int(interval_s.strip()); body=body.strip()
        if interval_s<600 or interval_s>604800 or not body: raise ValueError()
    except Exception:
        return await m.answer('Format: /announce 600 | E’lon matni (kamida 10 daqiqa)')
    import json
    await db.execute('DELETE FROM automations WHERE user_id=? AND kind="group_announcement"',(m.chat.id,))
    await db.execute('INSERT INTO automations(user_id,kind,config,enabled) VALUES(?,?,?,1)',(m.chat.id,'group_announcement',json.dumps({'chat_id':m.chat.id,'interval':interval_s,'text':body,'last_sent':__import__('time').time(),'owner_id':m.from_user.id},ensure_ascii=False)))
    await m.answer('Guruh e’loni sozlandi. Interval kamida 10 daqiqa.')

@router.message(F.text == '/stopannounce')
async def stop_announcement(m:Message,db):
    if m.chat.type=='private': return
    try:
        member=await m.bot.get_chat_member(m.chat.id,m.from_user.id)
        if member.status not in ('administrator','creator'): return await m.answer('Faqat guruh adminlari sozlay oladi.')
    except Exception: return await m.answer('Admin huquqini tekshirib bo‘lmadi.')
    await db.execute('UPDATE automations SET enabled=0 WHERE user_id=? AND kind="group_announcement"',(m.chat.id,))
    await m.answer('Avtomatik e’lon to‘xtatildi.')


@router.message(F.text == '/stopwelcome')
async def stop_welcome(m:Message,db):
    if m.chat.type=='private': return
    try:
        member=await m.bot.get_chat_member(m.chat.id,m.from_user.id)
        if member.status not in ('administrator','creator'): return await m.answer('Faqat guruh adminlari sozlay oladi.')
    except Exception: return await m.answer('Admin huquqini tekshirib bo‘lmadi.')
    await db.execute('UPDATE automations SET enabled=0 WHERE user_id=? AND kind="welcome"',(m.chat.id,))
    await m.answer('Auto Welcome o‘chirildi.')
