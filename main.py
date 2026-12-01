import asyncio, logging, json, time
from datetime import datetime, timezone, timedelta
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from config import config
from database.db import Database
from services.ai_service import AIService
from services.plans import expire_due
from modules.account_manager import AccountManager
from utils.middleware import ServicesMiddleware
from handlers import start, features, admin, groups, accounts

async def background_loop(db, bot):
    while True:
        try:
            expired = await expire_due(db)
            for person in expired:
                try: await bot.send_message(person['id'], 'PRO tarifingiz muddati tugadi. Hisobingiz FREE tarifiga o‘tkazildi. Uzaytirish: @suvorow1')
                except Exception: logging.exception('PRO expiry notification failed')
            candidates = await db.all('SELECT id,pro_until FROM users WHERE plan="PRO" AND pro_until IS NOT NULL AND warned=0')
            for person in candidates:
                try:
                    expiry = datetime.fromisoformat(person['pro_until'])
                    if expiry.tzinfo is None: expiry = expiry.replace(tzinfo=timezone.utc)
                    delta = expiry - datetime.now(timezone.utc)
                    if timedelta(0) < delta <= timedelta(hours=24):
                        await bot.send_message(person['id'], 'Eslatma: PRO tarifingiz 24 soat ichida tugaydi. Uzaytirish: @suvorow1')
                        await db.execute('UPDATE users SET warned=1 WHERE id=?',(person['id'],))
                except Exception: logging.exception('PRO reminder failed')
            rows = await db.all('SELECT * FROM automations WHERE kind="group_announcement" AND enabled=1')
            for row in rows:
                cfg = {}
                try:
                    cfg = json.loads(row['config']); interval = int(cfg.get('interval',0)); last = float(cfg.get('last_sent',0))
                    if interval >= 600 and time.time()-last >= interval:
                        user = await db.one('SELECT plan FROM users WHERE id=?',(cfg.get('owner_id',row['user_id']),))
                        suffix = '' if user and user['plan']=='PRO' else '\n\n____________________________________________\n@zwehelpbot Orqali xabar yuborildi.\n@zwehelpbot Telegram Account yordamchi'
                        await bot.send_message(int(cfg['chat_id']), cfg['text'] + suffix)
                        if cfg.get('owner_id'): await db.count(int(cfg['owner_id']),'group_messages_sent')
                        cfg['last_sent'] = time.time()
                        await db.execute('UPDATE automations SET config=? WHERE id=?',(json.dumps(cfg,ensure_ascii=False),row['id']))
                except Exception:
                    logging.exception('Group announcement failed')
                    try:
                        await db.execute('UPDATE automations SET enabled=0 WHERE id=?',(row['id'],))
                        owner_id=int(cfg.get('owner_id',0))
                        if owner_id: await bot.send_message(owner_id,'Guruh avtomatik e’loni xatolik sabab to‘xtatildi. Guruhdagi bot ruxsatlarini tekshiring.')
                    except Exception: logging.exception('Could not notify automation owner')
        except Exception: logging.exception('Background scheduler failed')
        await asyncio.sleep(20)

async def main():
    if not config.bot_token:
        raise RuntimeError('BOT_TOKEN .env faylida sozlanmagan.')
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')
    db = Database(config.database_path); await db.init()
    ai = AIService(config.openai_api_key, config.openai_model)
    account_manager = AccountManager(db, config.telegram_api_id, config.telegram_api_hash, config.session_encryption_key)
    await account_manager.start_saved()
    bot = Bot(config.bot_token, default=DefaultBotProperties())
    dp = Dispatcher(); dp.update.middleware(ServicesMiddleware(db, ai, account_manager))
    dp['owner_id'] = config.owner_id
    dp.include_router(start.router); dp.include_router(admin.router); dp.include_router(groups.router)
    dp.include_router(accounts.router); dp.include_router(features.router)
    task = asyncio.create_task(background_loop(db, bot))
    try: await dp.start_polling(bot)
    finally:
        task.cancel()
        await account_manager.close()
        await bot.session.close()

if __name__ == '__main__': asyncio.run(main())
