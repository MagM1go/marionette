class DemotePresenter:
    @staticmethod
    def present(user_mention: str, role: str) -> str:
        return f"{user_mention} освобождён от прав `{role}`"
