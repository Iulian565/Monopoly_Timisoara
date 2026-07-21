from random import randint


class DiceService:
    @staticmethod
    def roll_two_dice() -> tuple[int, int]:
        return randint(1, 6), randint(1, 6)
