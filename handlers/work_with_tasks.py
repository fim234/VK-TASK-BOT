
from vkbottle import Bot
from vkbottle.bot import Message
from database.service import (
    add_user, add_task, isUser, isTask, tasks_on_user, 
    name_user, del_task, complete_task, check_status,
    check_completed, check_active, get_next_task_id
)
from states.states import States
from datetime import datetime
from keyboards.main_keyboard import keyboard as main_keyboard
from keyboards.main_keyboard import keyboard_cancel
# ============Проверка валидности даты===========
def is_valid_date(date_string):
    """Проверка валидности даты в формате ГГГГ-ММ-ДД (дата не может быть в прошлом)"""
    try:
        deadline_date = datetime.strptime(date_string, '%Y-%m-%d').date()
        current_date = datetime.now().date()
        return deadline_date >= current_date
    except ValueError:
        return False

def cancel(bot: Bot):
    async def cancel_action(message: Message):
        await bot.state_dispenser.delete(message.peer_id)
        await message.answer('Вы возвращены в главное меню', keyboard=main_keyboard)
    return cancel_action

# ==============Добавление задачи==========
def add_task_handler(bot: Bot):
    @bot.on.message(text=['/newtask',"Добавить задачу"])
    async def initialize(message: Message):
        await bot.state_dispenser.set(message.peer_id, States.WAIT_FOR_TASK)
        await message.answer('Введите имя задачи', keyboard=keyboard_cancel)
    
    @bot.on.message(state=States.WAIT_FOR_TASK)
    async def wait_for_deadline(message: Message):
        taskname = message.text.strip()
        if taskname.lower() in ['/cancel','назад']:
            cancel_func = cancel(bot)
            await cancel_func(message)
            return
            
        if not taskname:
            await message.answer('Имя задачи не может быть пустым. Попробуйте снова /newtask', keyboard=main_keyboard)
            return
            
        await bot.state_dispenser.set(message.peer_id, States.WAIT_FOR_DEADLINE, name=taskname)
        await message.answer('Введи дедлайн в формате ГГГГ-ММ-ДД (например, 2026-01-01)', keyboard=keyboard_cancel)
    
    @bot.on.message(state=States.WAIT_FOR_DEADLINE)
    async def create_new_task(message: Message):
        user_id = message.from_id
        state_data = await bot.state_dispenser.get(message.peer_id)
        
        if not state_data or not state_data.payload:
            await message.answer("❌ Сессия истекла. Начните заново с /newtask", keyboard=main_keyboard)
            await bot.state_dispenser.delete(message.peer_id)
            return 
            
        taskname = state_data.payload.get('name')
        created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        deadline = message.text.strip()
        
        if deadline.lower() in ['/cancel','назад']:
            cancel_func = cancel(bot)
            await cancel_func(message)
            return
            
        if not is_valid_date(deadline):
            await message.answer('❌ Неверный формат даты или дата в прошлом. Используйте ГГГГ-ММ-ДД (не ранее сегодняшнего дня)', keyboard=keyboard_cancel)
            return
        
        task_id = await get_next_task_id(user_id)
        
        await add_task(user_id, task_id, taskname, created_at, deadline)
        
        if await isTask(user_id, taskname):
            await message.answer(f'✅ Задача "{taskname}" добавлена! Дедлайн: {deadline}', keyboard=main_keyboard)
            await bot.state_dispenser.delete(message.peer_id)
        else:
            await message.answer('❌ Произошла ошибка при добавлении задачи', keyboard=keyboard_cancel)

# =================Отображение профиля============
def profile_handler(bot: Bot):
    @bot.on.message(text=['/profile','Показать профиль'])
    async def check_profile(message: Message):
        user_id = message.from_id
        info_tasks = await tasks_on_user(user_id)
        info_user = await name_user(user_id)
        
        if not info_user:
            await message.answer('❌ Пользователь не найден', keyboard=main_keyboard)
            return
            
        text = f'👤 Ваше имя - {info_user[0][0]}\n'
        
        if not info_tasks:
            text += '📭 У вас нет задач'
        else:
            text += '📋 Ваши задачи:\n'
            for idx, task in enumerate(info_tasks, 1):
                text += f'{idx}. {task[1]}, дедлайн: {task[2]}, статус: {task[3]}\n'
        
        await message.answer(text, keyboard=main_keyboard)

# ==============Удаление задачи============
def del_task_handler(bot: Bot):
    @bot.on.message(text=['/delete_task','Удалить задачу'])
    async def del_task_start(message: Message):
        user_id = message.from_id
        info_tasks = await tasks_on_user(user_id)
        
        if not info_tasks:
            await bot.state_dispenser.delete(message.peer_id)
            await message.answer("❌ У вас нет активных задач для удаления!", keyboard=main_keyboard)
            return
        
        text = "🗑 Выберите номер задачи для удаления:\n\n"
        text += "📋 Ваши задачи:\n"
        for idx, task in enumerate(info_tasks, 1):
            text += f"{idx}. {task[1]} (дедлайн: {task[2]}, статус: {task[3]})\n"
        
        await message.answer(text, keyboard=keyboard_cancel)
        
        await bot.state_dispenser.set(
            message.peer_id,
            States.WAIT_FOR_TASK_DELETE,
            info_tasks=info_tasks,
            user_id=user_id
        )
    
    @bot.on.message(state=States.WAIT_FOR_TASK_DELETE)
    async def delete_task_handler(message: Message):
        user_input = message.text.strip()
        
        if user_input.lower() in ['/cancel','назад']:
            cancel_func = cancel(bot)
            await cancel_func(message)
            return
            
        if not user_input.isdigit():
            await message.answer('❌ Пожалуйста, введите номер задачи (число)', keyboard=keyboard_cancel)
            return
        
        state_data = await bot.state_dispenser.get(message.peer_id)
        
        if not state_data or not state_data.payload:
            await message.answer("❌ Сессия истекла. Пожалуйста, начните заново с /delete_task", keyboard=main_keyboard)
            return
        
        info_tasks = state_data.payload.get('info_tasks', [])
        user_id = state_data.payload.get('user_id')
        
        if not info_tasks:
            try:
                await bot.state_dispenser.delete(message.peer_id)
            except KeyError:
                pass
            await message.answer("❌ У вас нет активных задач для удаления!", keyboard=main_keyboard)
            return
        
        task_num = int(user_input)
        
        if task_num < 1 or task_num > len(info_tasks):
            await message.answer(f'❌ Неверный ввод. Введите число от 1 до {len(info_tasks)}', keyboard=keyboard_cancel)
            return
        
        task_id = info_tasks[task_num - 1][0]
        task_name = info_tasks[task_num - 1][1]
        
        await del_task(user_id, task_id)
        
        if not await isTask(user_id, task_name):
            await message.answer(f'✅ Задача "{task_name}" удалена!', keyboard=main_keyboard)
        else:
            await message.answer('❌ Ошибка при удалении задачи', keyboard=main_keyboard)
        
        await bot.state_dispenser.delete(message.peer_id)

# ==============Завершение задачи============
def complete_task_handler(bot: Bot):
    @bot.on.message(text=['/complete','Завершить задачу'])
    async def which_task(message: Message):
        user_id = message.from_id
        info_tasks = await tasks_on_user(user_id)
        active_tasks = [t for t in info_tasks if t[3] == 'active']
        
        if not active_tasks:
            try:
                await bot.state_dispenser.delete(message.peer_id)
            except KeyError:
                pass
            await message.answer("❌ У вас нет активных задач для выполнения!", keyboard=main_keyboard)
            return
        else:
            text = "✅ Выберите номер задачи для выполнения:\n\n"
            text += "📋 Ваши активные задачи:\n"
            for idx, task in enumerate(active_tasks, 1):
                text += f"{idx}. {task[1]} (дедлайн: {task[2]})\n"
            
            await message.answer(text, keyboard=keyboard_cancel)
            await bot.state_dispenser.set(message.peer_id, States.WAIT_FOR_TASK_COMPLETE, info_tasks=active_tasks)

    @bot.on.message(state=States.WAIT_FOR_TASK_COMPLETE)
    async def complete(message: Message):
        user_id = message.from_id
        
        if message.text.lower() in ['/cancel','назад']:
            cancel_func = cancel(bot)
            await cancel_func(message)
            return
            
        if not message.text.isdigit():
            await message.answer('❌ Неверный ввод. Введите номер задачи (число)', keyboard=keyboard_cancel)
            return
        
        num = int(message.text)
        state_data = await bot.state_dispenser.get(message.peer_id)
        
        if not state_data or not state_data.payload:
            await message.answer("❌ Сессия истекла. Попробуйте снова /complete", keyboard=main_keyboard)
            return
        
        info_tasks = state_data.payload.get('info_tasks', [])
        
        if num < 1 or num > len(info_tasks):
            await message.answer(f'❌ Неверный номер. Введите число от 1 до {len(info_tasks)}', keyboard=keyboard_cancel)
            return
        
        task_id = info_tasks[num - 1][0]
        task_name = info_tasks[num - 1][1]
        
        await complete_task(user_id, task_id)
        
        status = await check_status(user_id, task_id)
        if status == 'completed':
            await message.answer(f'✅ Задача "{task_name}" завершена!', keyboard=main_keyboard)
        else:
            await message.answer('❌ Попробуйте еще раз, задача не завершена', keyboard=main_keyboard)
        
        await bot.state_dispenser.delete(message.peer_id)

# ==============Просмотр выполненных задач============
def check_completed_tasks_handler(bot: Bot):
    @bot.on.message(text=['/completed','Посмотреть список завершенных задач'])
    async def completed(message: Message):
        user_id = message.from_id
        info = await check_completed(user_id)
        
        if not info:
            try:
                await bot.state_dispenser.delete(message.peer_id)
            except KeyError:
                pass
            await message.answer('📭 У вас нет выполненных задач', keyboard=main_keyboard)
            return
            
        text = '✅ Выполненные задачи:\n'
        for idx, task in enumerate(info, 1):
            text += f'{idx}. {task[1]}\n'
        
        await message.answer(text, keyboard=main_keyboard)

# ==============Просмотр активных задач============
def check_active_tasks_handler(bot: Bot):
    @bot.on.message(text=['/active','Посмотреть активные задачи'])
    async def active(message: Message):
        user_id = message.from_id
        info = await check_active(user_id)
        
        if not info:
            try:
                await bot.state_dispenser.delete(message.peer_id)
            except KeyError:
                pass
            await message.answer('📭 У вас нет активных задач', keyboard=main_keyboard)
            return
            
        text = '🟢 Активные задачи:\n'
        for idx, task in enumerate(info, 1):
            text += f'{idx}. {task[1]}\n'
        
        await message.answer(text, keyboard=main_keyboard)

def cancel(bot: Bot):
    async def cancel_action(message: Message):
        try:
            await bot.state_dispenser.delete(message.peer_id)
        except KeyError:
            pass
        await message.answer('Вы возвращены в главное меню', keyboard=main_keyboard)
    return cancel_action