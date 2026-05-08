from vkbottle import BaseStateGroup

class States(BaseStateGroup):
    WAIT_FOR_NAME = 0
    WAIT_FOR_TASK = 1
    WAIT_FOR_DEADLINE = 2
    WAIT_FOR_TASK_DELETE = 3
    WAIT_FOR_TASK_COMPLETE = 4