from aiogram import Bot, Dispatcher, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils import executor
from aiogram.dispatcher.filters import Command

API_TOKEN = 'YOUR_BOT_TOKEN'
ADMIN_IDS = {111111111, 222222222}  # 👈 Yaha aap jitne admin chaho unke Telegram IDs daal do

banned_users = set()

bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)

@dp.message_handler(commands=["start"])
async def start_cmd(message: types.Message):
    user = message.from_user

    # Agar user banned hai, ignore karo
    if user.id in banned_users:
        await message.reply("⛔ Aap banned ho is bot se.")
        return

    # Sabhi admins ko user info bhejo
    keyboard = InlineKeyboardMarkup()
    keyboard.add(
        InlineKeyboardButton("🚫 Ban", callback_data=f"ban_{user.id}"),
        InlineKeyboardButton("✅ Unban", callback_data=f"unban_{user.id}")
    )

    text = f"👤 User: @{user.username or 'NoUsername'} (ID: {user.id})"

    for admin_id in ADMIN_IDS:
        await bot.send_message(chat_id=admin_id, text=text, reply_markup=keyboard)

    await message.reply("✅ Aapka request admin(s) ko bhej diya gaya hai.")

@dp.callback_query_handler()
async def handle_callbacks(callback_query: types.CallbackQuery):
    data = callback_query.data
    user_id = callback_query.from_user.id

    if user_id not in ADMIN_IDS:
        await callback_query.answer("❌ Aap is action ke authorized nahi ho.")
        return

    if data.startswith("ban_"):
        target_id = int(data.split("_")[1])
        banned_users.add(target_id)
        await callback_query.answer("✅ User banned.")
    elif data.startswith("unban_"):
        target_id = int(data.split("_")[1])
        banned_users.discard(target_id)
        await callback_query.answer("✅ User unbanned.")

if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=True)
