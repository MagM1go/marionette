class UnsubscribePresenter:
    @staticmethod
    def present(character_name: str) -> str:
        return f"Вы отписались от **{character_name}**\nВсё-таки пожалели?"

    @staticmethod
    def present_target_prompt() -> str:
        return "От какого персонажа игрока отписаться?"
