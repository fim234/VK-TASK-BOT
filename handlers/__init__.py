
from vkbottle import Bot

from .main import initialize as init
from .work_with_tasks import  (
    add_task_handler, profile_handler, del_task_handler,
    complete_task_handler, check_completed_tasks_handler,
    check_active_tasks_handler
)
def initialize(bot:Bot):
    init(bot)

def add_task(bot:Bot):
    
    add_task_handler(bot)
def check_profile(bot:Bot):
    
    profile_handler(bot)

def delete_task(bot:Bot):
    
    del_task_handler(bot)

def complete(bot:Bot):
    
    complete_task_handler(bot)

def check_completed(bot:Bot):
    
    check_completed_tasks_handler(bot)

def check_active(bot:Bot):
    check_active_tasks_handler(bot)



    