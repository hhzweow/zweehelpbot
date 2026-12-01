from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from languages.strings import t

def main_menu(lang):
    keys = ['ai','account','automation','groups','translate','templates','stats','plans','settings']
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=t(lang,k))] for k in keys], resize_keyboard=True)
