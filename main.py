import os
import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from yt_dlp import YoutubeDL

TOKEN = '8710992589:AAFSVZtIy-wkgkhJIsh5X75JrLVjcfJhpL4'

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Створюємо папки
for folder in ['downloads', 'registration']:
    os.makedirs(folder, exist_ok=True)

def download_video(url, quality_height, mute=False):
    out_tmpl = f'downloads/%(id)s_{quality_height}.%(ext)s'
    
    # Формуємо рядок вибору якості (наприклад, "bestvideo[height<=720]+bestaudio/best")
    if mute:
        format_str = f'bestvideo[height<={quality_height}]'
    else:
        format_str = f'bestvideo[height<={quality_height}]+bestaudio/best'

    ydl_opts = {
        'format': format_str,
        'outtmpl': out_tmpl,
        'merge_output_format': 'mp4',
        'quiet': True,
    }

    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return ydl.prepare_filename(info)

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("Здоров! Кидай посилання, а потім виберемо якість (від 144p до 1440p+). 🎥")

@dp.message(F.text.contains("http"))
async def quality_menu(message: types.Message):
    url = message.text
    builder = InlineKeyboardBuilder()
    
    # Список кнопок з різною висотою кадру
    # 144p, 360p, 720p, 1080p, 1440p (це майже твій запит про 1488)
    qualities = [144, 360, 720, 1080, 1440]
    
    for q in qualities:
        builder.row(
            types.InlineKeyboardButton(text=f"{q}p ✅", callback_data=f"q|{q}|{url}"),
            types.InlineKeyboardButton(text=f"{q}p 🔇", callback_data=f"m|{q}|{url}")
        )
    
    await message.answer("Вибери якість (✅ - зі звуком, 🔇 - без):", reply_markup=builder.as_markup())

@dp.callback_query(F.data.startswith(("q|", "m|")))
async def process_dl(callback: types.CallbackQuery):
    data = callback.data.split("|")
    mode = data[0] # 'q' - звук, 'm' - мут
    res = data[1]  # висота
    url = data[2]
    
    is_mute = True if mode == 'm' else False
    
    await callback.message.edit_text(f"Качаю в {res}p... Почекай, бо великі файли грузяться довше. ⏳")

    try:
        file_path = await asyncio.to_thread(download_video, url, res, is_mute)
        
        if os.path.exists(file_path):
            video = types.FSInputFile(file_path)
            await callback.message.answer_video(video, caption=f"Якість: {res}p {'(без звуку)' if is_mute else ''}")
            os.remove(file_path)
        
        await callback.message.delete()
    except Exception as e:
        await callback.message.answer(f"Помилка! Можливо, такої якості немає для цього відео. 🛑")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
 
