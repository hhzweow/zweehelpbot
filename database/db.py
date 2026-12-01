import aiosqlite, os

class Database:
    def __init__(self, path): self.path = path
    async def init(self):
        os.makedirs(os.path.dirname(self.path) or '.', exist_ok=True)
        async with aiosqlite.connect(self.path) as db:
            await db.executescript('''
            PRAGMA journal_mode=WAL;
            CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT, first_name TEXT, lang TEXT DEFAULT '', plan TEXT DEFAULT 'FREE', pro_until TEXT, banned INTEGER DEFAULT 0, created_at TEXT DEFAULT CURRENT_TIMESTAMP, warned INTEGER DEFAULT 0);
            CREATE TABLE IF NOT EXISTS channels(id INTEGER PRIMARY KEY AUTOINCREMENT, chat TEXT UNIQUE NOT NULL, url TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS templates(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, name TEXT NOT NULL, body TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(user_id,name));
            CREATE TABLE IF NOT EXISTS automations(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, kind TEXT NOT NULL, config TEXT NOT NULL, enabled INTEGER DEFAULT 1, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS logs(id INTEGER PRIMARY KEY AUTOINCREMENT, admin_id INTEGER, action TEXT, target_id INTEGER, details TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS counters(user_id INTEGER, key TEXT, value INTEGER DEFAULT 0, PRIMARY KEY(user_id,key));
            CREATE TABLE IF NOT EXISTS backups(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, payload TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS admins(user_id INTEGER PRIMARY KEY, added_by INTEGER NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS user_settings(user_id INTEGER NOT NULL, key TEXT NOT NULL, value TEXT NOT NULL, PRIMARY KEY(user_id,key));
            CREATE TABLE IF NOT EXISTS accounts(id INTEGER PRIMARY KEY AUTOINCREMENT, owner_id INTEGER NOT NULL, telegram_user_id INTEGER NOT NULL, username TEXT, phone_masked TEXT, session_cipher TEXT NOT NULL, is_active INTEGER DEFAULT 1, created_at TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(owner_id,telegram_user_id));
            CREATE TABLE IF NOT EXISTS autoreply_state(account_id INTEGER NOT NULL, peer_id INTEGER NOT NULL, last_sent REAL NOT NULL, PRIMARY KEY(account_id,peer_id));
            ''')
            await db.commit()
    async def execute(self, sql, args=()):
        async with aiosqlite.connect(self.path) as db:
            cur=await db.execute(sql,args); await db.commit(); return cur.lastrowid
    async def one(self, sql,args=()):
        async with aiosqlite.connect(self.path) as db:
            db.row_factory=aiosqlite.Row; cur=await db.execute(sql,args); r=await cur.fetchone(); return dict(r) if r else None
    async def all(self, sql,args=()):
        async with aiosqlite.connect(self.path) as db:
            db.row_factory=aiosqlite.Row; cur=await db.execute(sql,args); return [dict(x) for x in await cur.fetchall()]
    async def user(self, u):
        await self.execute('INSERT OR IGNORE INTO users(id,username,first_name) VALUES(?,?,?)',(u.id,u.username,u.first_name or ''))
        await self.execute('UPDATE users SET username=?,first_name=? WHERE id=?',(u.username,u.first_name or '',u.id))
        return await self.one('SELECT * FROM users WHERE id=?',(u.id,))
    async def log(self, admin, action, target=None, details=''):
        await self.execute('INSERT INTO logs(admin_id,action,target_id,details) VALUES(?,?,?,?)',(admin,action,target,details))
    async def count(self, uid, key):
        await self.execute('INSERT INTO counters(user_id,key,value) VALUES(?,?,1) ON CONFLICT(user_id,key) DO UPDATE SET value=value+1',(uid,key))
    async def setting(self, uid, key, default=None):
        row=await self.one('SELECT value FROM user_settings WHERE user_id=? AND key=?',(uid,key))
        return row['value'] if row else default
    async def set_setting(self, uid, key, value):
        await self.execute('INSERT INTO user_settings(user_id,key,value) VALUES(?,?,?) ON CONFLICT(user_id,key) DO UPDATE SET value=excluded.value',(uid,key,str(value)))
    async def is_admin(self, uid, owner_id=0):
        if owner_id and uid==owner_id: return True
        return bool(await self.one('SELECT 1 ok FROM admins WHERE user_id=?',(uid,)))
