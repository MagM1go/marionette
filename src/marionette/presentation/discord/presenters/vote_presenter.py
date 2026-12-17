class VotePresenter:
    @staticmethod
    def present(name: str) -> str:
        return f"Вы отдали свой голос за **{name}**. Молитесь, чтобы он или она Вас не подвели."
    
    @staticmethod
    def present_target_prompt() -> str:
        return "Выберите персонажа игрока, за которого отдадите голос."
