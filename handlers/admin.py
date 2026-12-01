from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from services.plans import grant_pro
from datetime import datetime, timezone
router=Router()

def owner(uid, owner_id): return bool(owner_id) and uid==owner_id

async def allowed(m,db,owner_id):
    return await db.is_admin(m.from_user.id,owner_id)

@router.message(Command('admin'))
async def admin(m:Message,db,owner_id:int):
    if not await allowed(m,db,owner_id): return await m.answer('Ruxsat yo‘q.')
    u=await db.one('SELECT COUNT(*) n FROM users'); p=await db.one('SELECT COUNT(*) n FROM users WHERE plan="PRO"'); b=await db.one('SELECT COUNT(*) n FROM users WHERE banned=1')
    await m.answer(f"ZWEHELP ADMIN PANEL\nFoydalanuvchilar: {u['n']}\nPRO: {p['n']}\nBloklangan: {b['n']}\n\nBuyruqlar:\n/pro ID 7d|14d|1m|5m|life\n/ban ID | /unban ID\n/users [sahifa]\n/ownerstats\n/addchannel @kanal https://t.me/kanal\n/delchannel @kanal\n/subon | /suboff\n/addadmin ID | /deladmin ID\n/broadcast MATN\n/logs")

@router.message(Command('ownerstats'))
async def stats(m:Message,db,owner_id:int):
    if not await allowed(m,db,owner_id): return
    total=(await db.one('SELECT COUNT(*) n FROM users'))['n']; pro=(await db.one('SELECT COUNT(*) n FROM users WHERE plan="PRO"'))['n']; banned=(await db.one('SELECT COUNT(*) n FROM users WHERE banned=1'))['n']
    today=(await db.one("SELECT COUNT(*) n FROM users WHERE date(created_at)=date('now')"))['n']
    await m.answer(f"Jami: {total}\nFREE: {total-pro}\nPRO: {pro}\nBan: {banned}\nBugun ro‘yxatdan o‘tgan: {today}")

@router.message(Command('addadmin'))
async def add_admin(m:Message,db,owner_id:int):
    if not owner(m.from_user.id,owner_id): return
    p=(m.text or '').split()
    if len(p)!=2 or not p[1].isdigit(): return await m.answer('Format: /addadmin TELEGRAM_ID')
    uid=int(p[1]); await db.execute('INSERT OR IGNORE INTO admins(user_id,added_by) VALUES(?,?)',(uid,m.from_user.id)); await db.log(m.from_user.id,'add_admin',uid); await m.answer('Administrator qo‘shildi.')

@router.message(Command('deladmin'))
async def del_admin(m:Message,db,owner_id:int):
    if not owner(m.from_user.id,owner_id): return
    p=(m.text or '').split()
    if len(p)!=2 or not p[1].isdigit(): return await m.answer('Format: /deladmin TELEGRAM_ID')
    uid=int(p[1]); await db.execute('DELETE FROM admins WHERE user_id=?',(uid,)); await db.log(m.from_user.id,'delete_admin',uid); await m.answer('Administrator olib tashlandi.')

@router.message(Command('addchannel'))
async def addchannel(m:Message,db,owner_id:int):
    if not await allowed(m,db,owner_id): return
    p=(m.text or '').split()
    if len(p)!=3:return await m.answer('Format: /addchannel @kanal https://t.me/kanal')
    await db.execute('INSERT OR REPLACE INTO channels(chat,url) VALUES(?,?)',(p[1],p[2])); await db.log(m.from_user.id,'add_channel',None,p[1]); await m.answer('Kanal qo‘shildi. Botni kanalga admin qiling.')

@router.message(Command('delchannel'))
async def delchannel(m:Message,db,owner_id:int):
    if not await allowed(m,db,owner_id):return
    p=(m.text or '').split(maxsplit=1)
    if len(p)<2:return await m.answer('Format: /delchannel @kanal')
    await db.execute('DELETE FROM channels WHERE chat=?',(p[1],)); await db.log(m.from_user.id,'delete_channel',None,p[1]); await m.answer('Kanal o‘chirildi.')

@router.message(Command('subon'))
async def subon(m:Message,db,owner_id:int):
    if not await allowed(m,db,owner_id): return
    await db.execute("INSERT INTO settings(key,value) VALUES('mandatory_sub','1') ON CONFLICT(key) DO UPDATE SET value='1'")
    await db.log(m.from_user.id,'mandatory_sub_on'); await m.answer('Majburiy obuna yoqildi.')

@router.message(Command('suboff'))
async def suboff(m:Message,db,owner_id:int):
    if not await allowed(m,db,owner_id): return
    await db.execute("INSERT INTO settings(key,value) VALUES('mandatory_sub','0') ON CONFLICT(key) DO UPDATE SET value='0'")
    await db.log(m.from_user.id,'mandatory_sub_off'); await m.answer('Majburiy obuna o‘chirildi.')

@router.message(Command('pro'))
async def pro(m:Message,db,owner_id:int):
    if not await allowed(m,db,owner_id):return
    p=(m.text or '').split()
    if len(p)!=3 or not p[1].isdigit():return await m.answer('Format: /pro ID 7d|14d|1m|5m|life')
    target=int(p[1])
    try:
        until=await grant_pro(db,target,p[2]); await db.log(m.from_user.id,'grant_pro',target,p[2]); await m.answer(f'PRO berildi. Tugash: {until or "Uzluksiz"}')
    except Exception as e: await m.answer(f'Xato: {e}')

@router.message(Command('ban'))
async def ban(m:Message,db,owner_id:int):
    if not await allowed(m,db,owner_id):return
    p=(m.text or '').split()
    if len(p)!=2 or not p[1].isdigit():return await m.answer('Format: /ban ID')
    target=int(p[1]); await db.execute('UPDATE users SET banned=1 WHERE id=?',(target,)); await db.log(m.from_user.id,'ban',target); await m.answer('Foydalanuvchi bloklandi.')

@router.message(Command('unban'))
async def unban(m:Message,db,owner_id:int):
    if not await allowed(m,db,owner_id):return
    p=(m.text or '').split()
    if len(p)!=2 or not p[1].isdigit():return await m.answer('Format: /unban ID')
    target=int(p[1]); await db.execute('UPDATE users SET banned=0 WHERE id=?',(target,)); await db.log(m.from_user.id,'unban',target); await m.answer('Blokdan chiqarildi.')

@router.message(Command('users'))
async def users(m:Message,db,owner_id:int):
    if not await allowed(m,db,owner_id):return
    p=(m.text or '').split(); page=max(1,int(p[1])) if len(p)>1 and p[1].isdigit() else 1; offset=(page-1)*20
    rows=await db.all('SELECT id,username,first_name,plan,banned,lang,created_at FROM users ORDER BY created_at DESC LIMIT 20 OFFSET ?',(offset,))
    out='\n'.join(f"{x['id']} | {x['first_name']} | @{x['username'] or '-'} | {x['plan']} | {x['lang']} | ban={x['banned']}" for x in rows)
    await m.answer((out or 'Foydalanuvchi yo‘q')+f'\n\nSahifa: {page}. Keyingi: /users {page+1}')

@router.message(Command('broadcast'))
async def broadcast(m:Message,db,owner_id:int,bot):
    if not await allowed(m,db,owner_id): return
    body=(m.text or '').partition(' ')[2].strip()
    if not body:return await m.answer('Format: /broadcast E’lon matni')
    ids=await db.all('SELECT id FROM users WHERE banned=0'); ok=0; failed=0
    await m.answer(f'{len(ids)} foydalanuvchiga yuborish boshlandi...')
    for row in ids:
        try: await bot.send_message(row['id'],body); ok+=1
        except Exception: failed+=1
        import asyncio; await asyncio.sleep(0.04)
    await db.log(m.from_user.id,'broadcast',None,f'ok={ok};failed={failed}')
    await m.answer(f'Tugatildi. Yuborildi: {ok}; xato: {failed}. Faqat botni boshlagan foydalanuvchilar.')

@router.message(Command('logs'))
async def logs(m:Message,db,owner_id:int):
    if not owner(m.from_user.id,owner_id):return
    rows=await db.all("SELECT * FROM logs WHERE created_at>=datetime('now','-7 days') ORDER BY id DESC LIMIT 50")
    await m.answer('\n'.join(f"{x['created_at']} | admin {x['admin_id']} | {x['action']} | target {x['target_id']} | {x['details']}" for x in rows) or 'Oxirgi 7 kunda log yo‘q')
