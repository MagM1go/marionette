class DisgisePresenter:
    @staticmethod
    def present_created(character_name: str) -> str:
        return f"Встречайте альтер-эго: **{character_name}**!"

    @staticmethod
    def present_edit_confirm(*, has_attachments: bool = False) -> str:
        if has_attachments:
            return "Изменить текст и добавить вложения к сообщению?"
        return "Изменить сообщение?"
