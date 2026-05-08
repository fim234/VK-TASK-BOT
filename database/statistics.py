# import aiosqlite

# async def created_of_all_time(user_id):
#     async with aiosqlite.connect('database/database.db') as data:
#         async with data.execute('''SELECT created_of_all_time FROM users
#                                 WHERE id = ?''',(user_id,)) as cursor:
#             info = await cursor.fetchall()
#             return info[0][0]

# async def created_this_week(user_id,dates):
#     all_info = []
#     async with aiosqlite.connect('database/database.db') as data:
#         for i in dates:
#             async with data.execute('''SELECT id_task,task_name,status,deadline FROM tasks
#                                     WHERE id = ? AND created_at = ?''',(user_id,i)) as cursor:
#                 info = await cursor.fetchall()
#                 all_info.append(info)
#         return all_info #[[(qqq,qqq,),(www,www)]]