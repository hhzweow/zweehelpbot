TEXT = {
'uz': {
'welcome':'ZWEHELP BOT’ga xush kelibsiz! Kerakli bo‘limni tanlang.', 'menu':'🏠 BOSH MENYU',
'ai':'🤖 AI ASSISTANT','account':'👤 TELEGRAM AKKAUNTLAR','automation':'⚙️ AVTOREPLY','groups':'👥 GURUHLAR',
'translate':'🌐 TARJIMA','templates':'📝 MESSAGE TEMPLATES','stats':'📊 STATISTIKA','plans':'💎 TARIF SOTIB OLISH','settings':'⚙️ SOZLAMALAR',
'saved':'Saqlandi.','ask_ai':'AI’ga yuboriladigan savolingizni yozing.','ask_translate':'Format: til kodi | matn. Masalan: ru | Salom',
'template_saved':'Shablon saqlandi.','unknown':'Tushunmadim. /menu buyrug‘ini yuboring.','check_sub':'✅ OBUNANI TEKSHIRISH',
'sub_required':'SALOM! UZUR, LEKIN BOTDAN TO‘LIQ FOYDALANISH UCHUN QUYIDAGI KANALLARGA OBUNA BO‘LISHINGIZ KERAK!',
'sub_ok':'Obuna tasdiqlandi!','sub_missing':'Hali barcha kanallarga obuna bo‘lmagansiz.','banned':'Botdan foydalanish cheklangan.',
'pro':'💎 Tariflar:\n7 kun — 10 000 so‘m\n14 kun — 25 000 so‘m\n1 oy — 40 000 so‘m\n5 oy — 130 000 so‘m\nUzluksiz — 400 000 so‘m\nSavdo: @suvorow1'},
'ru': {
'welcome':'Добро пожаловать в ZWEHELP BOT! Выберите раздел.','menu':'🏠 ГЛАВНОЕ МЕНЮ',
'ai':'🤖 AI ASSISTANT','account':'👤 TELEGRAM АККАУНТЫ','automation':'⚙️ АВТООТВЕТ','groups':'👥 ГРУППЫ',
'translate':'🌐 ПЕРЕВОД','templates':'📝 ШАБЛОНЫ','stats':'📊 СТАТИСТИКА','plans':'💎 ТАРИФЫ','settings':'⚙️ НАСТРОЙКИ',
'saved':'Сохранено.','ask_ai':'Отправьте вопрос для AI.','ask_translate':'Формат: код языка | текст. Например: uz | Привет',
'template_saved':'Шаблон сохранён.','unknown':'Не понял. Отправьте /menu.','check_sub':'✅ ПРОВЕРИТЬ ПОДПИСКУ',
'sub_required':'ДЛЯ ИСПОЛЬЗОВАНИЯ БОТА ПОДПИШИТЕСЬ НА КАНАЛЫ:','sub_ok':'Подписка подтверждена!','sub_missing':'Вы подписались не на все каналы.','banned':'Доступ к боту ограничен.',
'pro':'💎 Тарифы:\n7 дней — 10 000 сум\n14 дней — 25 000 сум\n1 месяц — 40 000 сум\n5 месяцев — 130 000 сум\nБессрочно — 400 000 сум\nСвязь: @suvorow1'},
'en': {
'welcome':'Welcome to ZWEHELP BOT! Choose a section.','menu':'🏠 MAIN MENU',
'ai':'🤖 AI ASSISTANT','account':'👤 TELEGRAM ACCOUNTS','automation':'⚙️ AUTOREPLY','groups':'👥 GROUPS',
'translate':'🌐 TRANSLATE','templates':'📝 MESSAGE TEMPLATES','stats':'📊 STATISTICS','plans':'💎 PLANS','settings':'⚙️ SETTINGS',
'saved':'Saved.','ask_ai':'Send your question for AI.','ask_translate':'Format: language code | text. Example: uz | Hello',
'template_saved':'Template saved.','unknown':'I did not understand. Send /menu.','check_sub':'✅ CHECK SUBSCRIPTION',
'sub_required':'PLEASE SUBSCRIBE TO THE CHANNELS TO USE THE BOT:','sub_ok':'Subscription confirmed!','sub_missing':'You have not subscribed to all channels.','banned':'Bot access is restricted.',
'pro':'💎 Plans:\n7 days — 10,000 UZS\n14 days — 25,000 UZS\n1 month — 40,000 UZS\n5 months — 130,000 UZS\nUnlimited — 400,000 UZS\nContact: @suvorow1'}
}
def t(lang: str, key: str) -> str:
    return TEXT.get(lang, TEXT['uz']).get(key, TEXT['uz'].get(key, key))
