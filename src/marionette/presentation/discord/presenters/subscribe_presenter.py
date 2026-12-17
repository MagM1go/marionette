class SubscribePresenter:
    @staticmethod
    def present(character_name: str) -> str:
        return f"Вы подписались на... **{character_name}**\nСерьёзно? Выбор ваш, не мешаю."

    @staticmethod
    def present_start() -> str:
        return "Подписка на автора. Выбирайте, кто будет следить."

    @staticmethod
    def present_target_prompt() -> str:
        return "На какого персонажа игрока подписаться?"
