"""QR-based Telegram account linking. No login codes or 2FA passwords are collected."""
import asyncio, io, logging, time
from telethon import TelegramClient, events
from telethon.sessions import StringSession
from telethon.errors import SessionPasswordNeededError
from aiogram.types import BufferedInputFile
from services.session_crypto import SessionCipher

class AccountManager:
    def __init__(self, db, api_id, api_hash, encryption_key):
        self.db, self.api_id, self.api_hash = db, api_id, api_hash
        self.cipher = SessionCipher(encryption_key) if encryption_key else None
        self.clients = {}  # account row id -> Telethon client
        self.pending = {}  # bot user id -> QR task

    @property
    def configured(self):
        return bool(self.api_id and self.api_hash and self.cipher)

    def _encrypt(self, session):
        if not self.cipher: raise RuntimeError('SESSION_ENCRYPTION_KEY sozlanmagan')
        return self.cipher.encrypt(session)

    def _decrypt(self, value):
        if not self.cipher: raise RuntimeError('SESSION_ENCRYPTION_KEY sozlanmagan')
        try: return self.cipher.decrypt(value)
        except ValueError as exc: raise RuntimeError(str(exc)) from exc

    async def start_saved(self):
        if not self.configured: return
        rows = await self.db.all('SELECT * FROM accounts WHERE is_active=1')
        for row in rows:
            try:
                client = TelegramClient(StringSession(self._decrypt(row['session_cipher'])), self.api_id, self.api_hash)
                await client.connect()
                if await client.is_user_authorized():
                    self._attach_autoreply(client, row['id'], row['owner_id'])
                    self.clients[row['id']] = client
                else:
                    await client.disconnect()
                    await self.db.execute('UPDATE accounts SET is_active=0 WHERE id=?',(row['id'],))
            except Exception:
                logging.exception('Saved account connection failed: %s', row['id'])

    def _attach_autoreply(self, client, account_id, owner_id):
        @client.on(events.NewMessage(incoming=True, func=lambda e: e.is_private))
        async def on_private_message(event):
            try:
                if event.sender_id == (await client.get_me()).id: return
                sender = await event.get_sender()
                if getattr(sender, 'bot', False): return
                enabled = await self.db.setting(owner_id, f'autoreply:{account_id}:enabled', '0')
                if enabled != '1': return
                body = await self.db.setting(owner_id, f'autoreply:{account_id}:text', 'Salom! Hozir javob bera olmayman. Keyinroq aloqaga chiqaman.')
                now = time.time()
                state = await self.db.one('SELECT last_sent FROM autoreply_state WHERE account_id=? AND peer_id=?',(account_id,event.sender_id))
                if state and now-float(state['last_sent']) < 21600: return
                user = await self.db.one('SELECT plan FROM users WHERE id=?',(owner_id,))
                if not user: return
                footer = '' if user['plan']=='PRO' else '\n\n____________________________________________\n@zwehelpbot Orqali xabar yuborildi.\n@zwehelpbot Telegram Account yordamchi'
                await event.reply(body[:3000] + footer)
                await self.db.execute('INSERT INTO autoreply_state(account_id,peer_id,last_sent) VALUES(?,?,?) ON CONFLICT(account_id,peer_id) DO UPDATE SET last_sent=excluded.last_sent',(account_id,event.sender_id,now))
                await self.db.count(owner_id,'autoreply_sent')
            except Exception: logging.exception('AutoReply handler failed')

    async def begin_qr(self, bot, owner_id, chat_id):
        if not self.configured:
            await bot.send_message(chat_id, 'Multi Account sozlanmagan. .env ichida TELEGRAM_API_ID, TELEGRAM_API_HASH va SESSION_ENCRYPTION_KEY kiriting.')
            return
        old = self.pending.get(owner_id)
        if old and not old.done(): old.cancel()
        task = asyncio.create_task(self._qr_login(bot, owner_id, chat_id))
        self.pending[owner_id] = task

    async def _qr_login(self, bot, owner_id, chat_id):
        client = TelegramClient(StringSession(), self.api_id, self.api_hash)
        try:
            await client.connect()
            import qrcode
            deadline = asyncio.get_running_loop().time() + 120
            authorized = False
            while asyncio.get_running_loop().time() < deadline:
                qr = await client.qr_login()
                img = qrcode.make(qr.url)
                bio = io.BytesIO(); img.save(bio, format='PNG')
                await bot.send_photo(chat_id, BufferedInputFile(bio.getvalue(), filename='zwehelp_qr.png'), caption='Telegram ilovasida Settings → Devices → Link Desktop Device bo‘limiga kiring va QR kodni skaner qiling. QR tez orada yangilanadi. Login kodi yoki 2FA parolini botga yubormang.')
                try:
                    await asyncio.wait_for(qr.wait(), timeout=min(22, max(1, deadline-asyncio.get_running_loop().time())))
                    authorized = True
                    break
                except asyncio.TimeoutError:
                    continue
                except SessionPasswordNeededError:
                    await bot.send_message(chat_id, 'Telegram qo‘shimcha 2FA tasdig‘ini talab qildi. Xavfsizlik uchun parolni botga yubormang. Ulanish bekor qilindi.')
                    return
            if not authorized:
                await bot.send_message(chat_id, 'QR orqali ulash vaqti tugadi. /connectaccount bilan qayta boshlang.')
                return
            me = await client.get_me()
            session = client.session.save()
            cipher = self._encrypt(session)
            phone = getattr(me, 'phone', None) or ''
            masked = ('+' + '*' * max(0,len(phone)-4) + phone[-4:]) if phone else ''
            await self.db.execute('INSERT INTO accounts(owner_id,telegram_user_id,username,phone_masked,session_cipher,is_active) VALUES(?,?,?,?,?,1) ON CONFLICT(owner_id,telegram_user_id) DO UPDATE SET username=excluded.username,phone_masked=excluded.phone_masked,session_cipher=excluded.session_cipher,is_active=1',(owner_id,me.id,me.username,masked,cipher))
            row = await self.db.one('SELECT id FROM accounts WHERE owner_id=? AND telegram_user_id=?',(owner_id,me.id))
            previous = self.clients.pop(row['id'], None)
            if previous:
                try: await previous.disconnect()
                except Exception: pass
            self._attach_autoreply(client,row['id'],owner_id)
            self.clients[row['id']] = client
            client = None
            await bot.send_message(chat_id, f'✅ Akkaunt xavfsiz ulandi: {me.first_name or "Telegram foydalanuvchisi"} (@{me.username or "username yo‘q"}).\nRo‘yxat: /accounts')
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logging.exception('QR login failed')
            await bot.send_message(chat_id, f'Akkaunt ulash amalga oshmadi: {type(exc).__name__}. /connectaccount bilan qayta urinib ko‘ring.')
        finally:
            if client:
                try: await client.disconnect()
                except Exception: pass
            if self.pending.get(owner_id) is asyncio.current_task():
                self.pending.pop(owner_id, None)

    async def list_accounts(self, owner_id):
        return await self.db.all('SELECT id,telegram_user_id,username,phone_masked,is_active,created_at FROM accounts WHERE owner_id=? ORDER BY id',(owner_id,))

    async def disconnect_account(self, owner_id, account_id):
        row = await self.db.one('SELECT id FROM accounts WHERE id=? AND owner_id=?',(account_id,owner_id))
        if not row: return False
        client = self.clients.pop(account_id,None)
        if client:
            try: await client.log_out()
            except Exception:
                try: await client.disconnect()
                except Exception: pass
        await self.db.execute('DELETE FROM accounts WHERE id=? AND owner_id=?',(account_id,owner_id))
        await self.db.execute('DELETE FROM autoreply_state WHERE account_id=?',(account_id,))
        await self.db.execute('DELETE FROM user_settings WHERE user_id=? AND key LIKE ?',(owner_id,f'autoreply:{account_id}:%'))
        return True

    async def close(self):
        for task in list(self.pending.values()): task.cancel()
        for client in list(self.clients.values()):
            try: await client.disconnect()
            except Exception: pass
        self.clients.clear()
