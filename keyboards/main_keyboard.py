from vkbottle import Keyboard,KeyboardButtonColor,Text

keyboard = (Keyboard(one_time=False,inline=False)
            .add(Text("Добавить задачу"), color=KeyboardButtonColor.POSITIVE)
            .add(Text('Показать профиль'))
            .row()
            .add(Text('Завершить задачу'))
            .add(Text('Удалить задачу'),color=KeyboardButtonColor.NEGATIVE))

keyboard_cancel = (Keyboard(one_time=False,inline=False)
                   .add(Text('Назад'),color=KeyboardButtonColor.NEGATIVE))