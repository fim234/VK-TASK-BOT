import os
from dotenv import load_dotenv
from vkbottle import Bot
from database import service
from handlers import initialize,add_task,check_profile,delete_task,complete,check_completed,check_active
# from handlers import full_stats

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
initialize(bot)
add_task(bot)
check_profile(bot)
delete_task(bot)
complete(bot)
check_completed(bot)
check_active(bot)

# full_stats(bot)

if __name__ == '__main__':
    import asyncio
    asyncio.run(service.create_table_users())
    asyncio.run(service.create_table_tasks())
    print('Бот запущен')
    bot.run_forever()
    
    