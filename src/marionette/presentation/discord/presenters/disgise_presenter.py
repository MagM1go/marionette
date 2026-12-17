class DisgisePresenter:
    @staticmethod
    def present_created(character_name: str) -> str:
        return f"Встречайте альтер-эго: **{character_name}**!"


    @staticmethod
    def present_edit_confirm() -> str:
        return "Изменить сообщение?"