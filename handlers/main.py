from vkbottle import Bot
from vkbottle.bot import Message
from database import service
from states.states import States
from datetime import datetime
from keyboards.main_keyboard import keyboard as main_keyboard



# ================Загрузка пользователя в БД============
def initialize(bot:Bot):
    @bot.on.message(text=["Начать", "/start"])
    async def start(message:Message):
        user_id = message.from_id
        user = await service.isUser(user_id)
        if not user:
            await bot.state_dispenser.set(message.peer_id,States.WAIT_FOR_NAME)
            await message.answer('Введи свое имя')
        else:
            await message.answer('Привет!',keyboard=main_keyboard)
    
    @bot.on.message(state=States.WAIT_FOR_NAME)
    async def get_name(message:Message):
        name = message.text.strip().title()
        user_id = message.from_id
        await service.add_user(user_id,name)
        user = await service.isUser(user_id)
        if user == True:
            await message.answer('Вы успешно добавлены',keyboard=main_keyboard)
            await bot.state_dispenser.delete(message.peer_id)
        else:
            await message.answer('Возникла ошибка, вы не добавлены')

