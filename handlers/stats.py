# from vkbottle import Bot
# from vkbottle.bot import Message
# from database import service,statistics
# from states.states import States
# from datetime import datetime
# from utils.count_days import count_week,current_time_formatted
# def all_stats(bot:Bot):
#     @bot.on.message(text='/stats')
#     async def check_stats(message:Message):
#         user_id = message.from_id
#         created_of_all_time = await statistics.created_of_all_time(user_id)
#         text = 'Ваша статистика\n'
#         text+=f'Всего заданий было создано: {created_of_all_time}\n'
        
        
#         days_a_week = count_week(str(current_time_formatted()))
#         info = await statistics.created_this_week(user_id,days_a_week)
#         text+='За неделю было созданы задачи(не удаленные):\n'
#         for i in info[0]:
#             text+=f'{i[0]}.{i[1]}. Статус - {i[2]}, Дэдлайн - {i[3]}\n'
#         await message.answer(text)

