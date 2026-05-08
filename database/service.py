

import aiosqlite
from datetime import datetime

async def create_table_users():
    async with aiosqlite.connect('database/database.db') as data:
        await data.execute('''
            CREATE TABLE IF NOT EXISTS users(
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL,
                created_of_all_time INTEGER DEFAULT 0
            )''')
        await data.commit()

async def create_table_tasks():
    async with aiosqlite.connect('database/database.db') as data:
        await data.execute('''
            CREATE TABLE IF NOT EXISTS tasks(
                id INTEGER,
                task_id INTEGER,
                task_name TEXT NOT NULL,
                status TEXT DEFAULT 'active',
                created_at DATETIME,
                deadline DATETIME,
                FOREIGN KEY (id) REFERENCES users(id)
            )''')
        await data.commit()

async def add_user(user_id, username):
    async with aiosqlite.connect('database/database.db') as data:
        await data.execute('''
            INSERT OR IGNORE INTO users (id, username, created_of_all_time) 
            VALUES (?, ?, 0)''', (user_id, username))
        await data.commit()

async def add_task(user_id, task_id, task_name, created_at, deadline):
    async with aiosqlite.connect('database/database.db') as data:
        await data.execute('''
            INSERT INTO tasks (id, task_id, task_name, created_at, deadline) 
            VALUES (?, ?, ?, ?, ?)''', (user_id, task_id, task_name, created_at, deadline))
        await data.commit()
    
    async with aiosqlite.connect('database/database.db') as data1:
        await data1.execute('''
            UPDATE users SET created_of_all_time = created_of_all_time + 1
            WHERE id = ?''', (user_id,))
        await data1.commit()

async def isUser(user_id):
    async with aiosqlite.connect('database/database.db') as data:
        async with data.execute('''
            SELECT * FROM users WHERE id = ?''', (user_id,)) as cursor:
            info = await cursor.fetchall()
        return bool(info)

async def isTask(user_id, task_name):
    async with aiosqlite.connect('database/database.db') as data:
        async with data.execute('''
            SELECT * FROM tasks WHERE id = ? AND task_name = ?''', (user_id, task_name)) as cursor:
            info = await cursor.fetchall()
        return bool(info)

async def tasks_on_user(user_id):
    """Получить все задачи пользователя (task_id, task_name, deadline, status)"""
    async with aiosqlite.connect('database/database.db') as data:
        async with data.execute('''
            SELECT task_id, task_name, deadline, status FROM tasks
            WHERE id = ? ORDER BY task_id''', (user_id,)) as cursor:  
            info = await cursor.fetchall()
            return info

async def name_user(user_id):
    async with aiosqlite.connect('database/database.db') as data:
        async with data.execute('''
            SELECT username FROM users WHERE id = ?''', (user_id,)) as cursor:
            info = await cursor.fetchall()
            return info

async def del_task(user_id, task_id):
    
    async with aiosqlite.connect('database/database.db') as data:
        
        await data.execute('''
            DELETE FROM tasks WHERE task_id = ? AND id = ?''', (task_id, user_id))
        await data.commit()
        
        
        await data.execute('''
            UPDATE tasks 
            SET task_id = task_id - 1 
            WHERE id = ? AND task_id > ?''', (user_id, task_id))
        await data.commit()

async def get_next_task_id(user_id):
    async with aiosqlite.connect('database/database.db') as data:
        async with data.execute('''
            SELECT MAX(task_id) FROM tasks WHERE id = ?''', (user_id,)) as cursor:
            result = await cursor.fetchone()
            max_id = result[0] if result[0] is not None else 0
            return max_id + 1

async def complete_task(user_id, task_id):
    async with aiosqlite.connect('database/database.db') as data:
        await data.execute('''
            UPDATE tasks SET status = 'completed'
            WHERE id = ? AND task_id = ?''', (user_id, task_id))
        await data.commit()

async def check_status(user_id, task_id):
    async with aiosqlite.connect('database/database.db') as data:
        async with data.execute('''
            SELECT status FROM tasks WHERE id = ? AND task_id = ?''', (user_id, task_id)) as cursor:
            info = await cursor.fetchall()
            if info:
                return info[0][0]
            return None

async def check_completed(user_id):
    async with aiosqlite.connect('database/database.db') as data:
        async with data.execute('''
            SELECT task_id, task_name FROM tasks
            WHERE id = ? AND status = 'completed' ''', (user_id,)) as cursor:
            info = await cursor.fetchall()
            return info

async def check_active(user_id):
    async with aiosqlite.connect('database/database.db') as data:
        async with data.execute('''
            SELECT task_id, task_name FROM tasks
            WHERE id = ? AND status = 'active' ''', (user_id,)) as cursor:
            info = await cursor.fetchall()
            return info

async def init_db():
    """Инициализация всех таблиц"""
    await create_table_users()
    await create_table_tasks()