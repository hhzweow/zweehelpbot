from datetime import datetime, timedelta, timezone
DURATIONS={'7d':7,'14d':14,'1m':30,'5m':150,'life':None}
async def grant_pro(db, target, duration):
    if duration not in DURATIONS: raise ValueError('Noto‘g‘ri muddat')
    exists=await db.one('SELECT id FROM users WHERE id=?',(target,))
    if not exists: raise ValueError('Foydalanuvchi avval /start bosgan bo‘lishi kerak')
    days=DURATIONS[duration]
    until=None if days is None else (datetime.now(timezone.utc)+timedelta(days=days)).isoformat()
    await db.execute('UPDATE users SET plan="PRO",pro_until=?,warned=0 WHERE id=?',(until,target))
    return until
async def expire_due(db):
    now=datetime.now(timezone.utc).isoformat()
    rows=await db.all('SELECT id FROM users WHERE plan="PRO" AND pro_until IS NOT NULL AND pro_until<=?',(now,))
    for r in rows: await db.execute('UPDATE users SET plan="FREE",pro_until=NULL,warned=0 WHERE id=?',(r['id'],))
    return rows
