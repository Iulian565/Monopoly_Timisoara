from app.models.game_player import GamePlayer


class PaymentService:
    @staticmethod
    def reward(player: GamePlayer, amount: int) -> None:
        player.money += amount

    @staticmethod
    def pay_bank(player: GamePlayer, amount: int) -> None:
        player.money -= amount
        if player.money < 0:
            player.bankrupt = True

    @staticmethod
    def transfer(payer: GamePlayer, receiver: GamePlayer, amount: int) -> int:
        paid_amount = min(max(payer.money, 0), amount)
        payer.money -= amount
        receiver.money += paid_amount
        if payer.money < 0:
            payer.bankrupt = True
        return paid_amount

    @staticmethod
    def pay_mortgage(player: GamePlayer, amount: int) -> None:
        player.money += amount

    @staticmethod
    def calculate_rent(base_rent: int, level: int = 0, monopoly: bool = False) -> int:
        rent = base_rent * (1 + level)
        return rent * 2 if monopoly else rent
