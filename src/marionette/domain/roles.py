from enum import StrEnum


class Roles(StrEnum):
    VIEWER = "Зритель"
    IDOL = "Айдол"
    ACTOR = "Актёр"
    MANGAKA = "Мангака"
    EDITOR = "Редактор"
    WRITER = "Писатель"
    AGENT = "Агент"
    LAWYER = "Юрист"
    MEDICINE = "Медик"
    STYLIST = "Стилист"
    SINGER = "Певец"


class HiddenRoles(StrEnum):
    MAFIA = "Мафия"


class AgencyRoles(StrEnum):
    DIRECTOR = "Директор агенства"
    MANAGER = "Менеджер агенства"
