# ZWEHELP BOT — loyiha

Python 3.10+ va aiogram 3 asosidagi Telegram yordamchi boti. Til tanlash va asosiy menyu: O‘zbek, Русский, English. Ayrim buyruq javoblari va admin matnlari hozircha o‘zbekcha.

## 1. O‘rnatish

1. Python 3.10 yoki yangiroq versiyasini o‘rnating.
2. Loyiha papkasida terminal oching.
3. Virtual muhit yarating: `python -m venv .venv`
4. Windows: `.venv\\Scripts\\activate` (Linux/Termux: `source .venv/bin/activate`).
5. Kutubxonalar: `pip install -r requirements.txt`
6. `.env.example` faylidan `.env` nusxa yarating.
7. `config.py` faylida `BOT_TOKEN` va boshqa qiymatlarni kiriting. OWNER_ID allaqachon 7602624563 qilib sozlangan. Render'da shu nomdagi Environment Variables ishlatiladi.
8. AI uchun `OPENAI_API_KEY` kiriting (ixtiyoriy).
9. `python main.py` buyrug‘i bilan ishga tushiring.

**Hech qachon `.env`, bot tokeni, API HASH yoki session kalitini GitHub’ga joylamang yoki chatga yubormang.**

## 2. Multi Account sozlash (QR orqali)

Bu loyiha login kodi yoki 2FA parolini bot chatida so‘ramaydi va qabul qilmaydi. Akkaunt ulash Telegram ilovasining QR tasdiqlash oqimi orqali amalga oshiriladi. QR tasdiqlangandan keyin serverda avtorizatsiyalangan sessiya shifrlangan holda saqlanadi. Server operatori sessiyani ishlatish imkoniga ega bo‘lishi mumkin; ulashdan oldin botdagi rozilik ogohlantirishini o‘qing.

1. `https://my.telegram.org` orqali o‘zingizning Telegram API ID va API HASH qiymatlaringizni oling.
2. `config.py` ga `API_ID` va `API_HASH` qiymatlarini kiriting (yoki Render'da Environment Variables sifatida kiriting).
3. Shifrlash kalitini yarating:
   `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`
4. Chiqqan kalitni `.env` dagi `SESSION_ENCRYPTION_KEY` ga kiriting. Kalitni yo‘qotmang: saqlangan akkaunt sessiyalarini qayta ochish uchun kerak bo‘ladi.
5. Botda `/connectaccount` yuboring. QR kodni boshqa qurilmadagi Telegram ilovasida Settings → Devices → Link Desktop Device orqali skaner qiling.
6. `/accounts` — ulangan akkauntlar; `/disconnectaccount ID` — akkauntni uzish va saqlangan sessiyani o‘chirish.

Agar Telegram qo‘shimcha 2FA tasdig‘ini talab qilsa, bot parol so‘ramaydi; ulash bekor qilinadi. Botni faqat o‘zingiz boshqaradigan, himoyalangan serverda ishlating. Server egasi ulangan akkaunt sessiyasiga texnik kirish imkoniga ega bo‘lishi mumkin.

## 3. Buyruqlar

### Foydalanuvchi
- `/start`, `/menu` — botni boshlash / menyu
- `/language uz|ru|en` — tilni almashtirish
- `/ai savol` — AI Assistant
- `/write rasmiy | e’lon matni` — AI Message Writer
- `/translate ru | matn` — tarjima
- `nom | shablon matni` — shablon yaratish yoki yangilash
- `/templates`, `/use nom`, `/deltemplate nom` — shablonlar
- `/backup` — sozlamalar va shablonlar backup’i; JSON fayl yuborish orqali tiklash
- `/mystats` — shaxsiy statistika
- `/connectaccount`, `/cancelconnect`, `/accounts`, `/disconnectaccount ID` — Multi Account
- `/autoreply on ID`, `/autoreply off ID` — AutoReply
- `/autoreplytext ID | matn` — AutoReply javobini sozlash

### Guruh (guruh adminlari)
- `/welcome Xush kelibsiz, {name}!` — Auto Welcome
- `/stopwelcome` — Auto Welcome o‘chirish
- `/announce 600 | E’lon matni` — kamida 10 daqiqalik avtomatik e’lon
- `/stopannounce` — avtomatik e’lonni o‘chirish

### OWNER / ADMIN
- `/admin` — boshqaruv paneli
- `/pro ID 7d|14d|1m|5m|life` — PRO berish
- `/ban ID`, `/unban ID` — foydalanuvchi cheklovi
- `/users [sahifa]`, `/ownerstats` — foydalanuvchilar va statistika
- `/addchannel @kanal https://t.me/kanal`, `/delchannel @kanal` — majburiy obuna kanallari
- `/subon`, `/suboff` — majburiy obuna
- `/addadmin ID`, `/deladmin ID` — administratorlar (faqat OWNER)
- `/broadcast MATN` — botni boshlagan foydalanuvchilarga e’lon
- `/logs` — OWNER uchun oxirgi 7 kunlik admin loglari

## 4. FREE / PRO

- Tariflar: 7 kun — 10 000 so‘m; 14 kun — 25 000 so‘m; 1 oy — 40 000 so‘m; 5 oy — 130 000 so‘m; uzluksiz — 400 000 so‘m.
- To‘lov hozircha avtomatik emas; savdo uchun `@suvorow1` bilan bog‘laniladi.
- FREE rejada bot avtomatik yuborgan AutoReply va guruh e’lonlariga bot imzosi qo‘shiladi.
- PRO rejada imzo qo‘shilmaydi. PRO muddati tugaganda FREE rejaga qaytadi.
- PRO limitlari bo‘yicha alohida kelishilmagan raqamlar kiritilmagan.

## 5. Funksiyalar holati

| Funksiya | Holat |
|---|---|
| O‘zbek/Rus/English menyu | Amalga oshirilgan |
| AI Assistant | OPENAI_API_KEY bo‘lsa ishlaydi |
| AI Message Writer | OPENAI_API_KEY bo‘lsa ishlaydi |
| AI Voice (voice-to-text + AI javob) | OPENAI_API_KEY bo‘lsa ishlaydi; TTS kiritilmagan |
| Auto Translate | MyMemory tashqi API; internet talab qiladi |
| Message Templates | Amalga oshirilgan |
| Cloud Backup / Restore | Shablonlar va foydalanuvchi sozlamalari uchun JSON backup |
| Smart Notifications | PRO muddati tugashidan 24 soat oldin va tugaganda xabar |
| Auto Statistics | AI, tarjima, voice, AutoReply hisoblagichlari va OWNER statistikasi |
| Auto Welcome | Guruh admini sozlaydi |
| Guruh Auto Message | Guruh admini sozlaydi; interval kamida 10 daqiqa |
| Multi Account | QR ulash, shifrlangan sessiyani saqlash, ro‘yxatlash va uzish; Telegram API ID/HASH va shifrlash kaliti kerak |
| AutoReply | Ulangan akkauntning shaxsiy chatlarida; har bir suhbatga 6 soatda ko‘pi bilan 1 javob |
| OWNER / ADMIN / PRO / majburiy obuna | Asosiy buyruqlar amalga oshirilgan |

### Foydalanuvchi qarori bilan rejadan olib tashlangan

- Profile Customizer / profilni avtomatik o‘zgartirish
- Nickname Clock
- AutoDelete
- AutoForward

Ushbu 4 funksiya menyu va kodda yoqilmagan.

## 6. Muhim cheklovlar va xavfsizlik

- Multi Account sessiyalari serverda shifrlangan holda saqlanadi. `SESSION_ENCRYPTION_KEY` yo‘qolsa, sessiyalarni ochib bo‘lmaydi.
- QR kodni faqat o‘zingizning akkauntingiz bilan skaner qiling. Begona akkauntni ulashga urinmang.
- Login kodi, 2FA paroli yoki session string bot chatiga yuborilmaydi.
- AutoReply barcha shaxsiy chatlarga javob berishi mumkin; yoqishdan oldin matn va ulanishni tekshiring. 6 soatlik suhbat cheklovi takroriy xabarlarni kamaytiradi.
- Botning majburiy obunani tekshirishi uchun bot har bir kanalda administrator bo‘lishi kerak.
- Hozirgi baza SQLite. PostgreSQL adapteri kiritilmagan.
- Avtomatik to‘lov integratsiyasi kiritilmagan.
- Telegram tokeni va haqiqiy API hisoblari berilmagani sababli real Telegram serverida end-to-end test bajarilmagan. Lokal 8 ta yordamchi test muvaffaqiyatli o‘tdi; kutubxonalar bilan to‘liq runtime va Telegram integratsiya sinovi hali bajarilmagan.
- Render bepul rejasi 24/7 ishlash yoki doimiy diskni kafolatlamaydi. Doimiy hosting uchun persistent disk yoki mos PostgreSQL xizmatini tanlang.
