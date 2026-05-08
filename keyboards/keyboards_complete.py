from vkbottle import Keyboard,KeyboardButtonColor,Text

keyboard = (Keyboard(one_time=True,inline=False)
            .add(Text('Завершить задачу'))
            .add(Text('Посмотреть список завершенных задач'))
            .row()
            .add(Text('Посмотреть активные задачи'))
            .add(Text('Назад'),color=KeyboardButtonColor.NEGATIVE))