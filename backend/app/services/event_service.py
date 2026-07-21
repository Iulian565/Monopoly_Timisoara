from random import choice

from app.models.game import Game
from app.models.game_player import GamePlayer
from app.services.payment_service import PaymentService


LOCAL_EVENTS = [
    {
        "id": "festival",
        "title": "Festival",
        "type": "reward",
        "value": 100,
        "description": "Primesti 100 bani de la banca.",
    },
    {
        "id": "bicicleta-libera",
        "title": "Bicicleta libera",
        "type": "double_next_roll",
        "value": 0,
        "description": "Urmatoarea aruncare valoreaza dublu.",
    },
    {
        "id": "lucrari-publice",
        "title": "Lucrari publice",
        "type": "tax",
        "value": 80,
        "description": "Platesti 80 bani catre banca.",
    },
    {
        "id": "bonus-turistic",
        "title": "Bonus turistic",
        "type": "draw_two",
        "value": 0,
        "description": "Tragi inca doua carti de eveniment local.",
    },
]

COMMUNITY_EVENTS = [
    {"id": "voluntariat", "title": "Voluntariat in cartier", "type": "reward", "value": 60},
    {"id": "reparatii", "title": "Reparatii la bloc", "type": "tax", "value": 40},
    {"id": "ajutor", "title": "Ajutor de la vecini", "type": "reward", "value": 30},
]


class EventService:
    @staticmethod
    def list_local_events() -> list[dict]:
        return LOCAL_EVENTS

    @staticmethod
    def list_community_events() -> list[dict]:
        return COMMUNITY_EVENTS

    @staticmethod
    def apply_local_event(player: GamePlayer, game: Game) -> str:
        return EventService.draw_local_event(player, game)["message"]

    @staticmethod
    def draw_local_event(player: GamePlayer, _: Game) -> dict:
        drawn_cards: list[dict] = []
        messages: list[str] = []
        EventService._draw_and_apply(player, drawn_cards, messages, allow_draw_two=True)
        return EventService._event_result(drawn_cards, messages)

    @staticmethod
    def apply_local_event_card(player: GamePlayer, _: Game, event: dict) -> dict:
        drawn_cards: list[dict] = [event]
        messages: list[str] = []
        EventService._apply_event_effect(player, event, messages)
        if event["type"] == "draw_two":
            for _ in range(2):
                EventService._draw_and_apply(player, drawn_cards, messages, allow_draw_two=False)
        return EventService._event_result(drawn_cards, messages)

    @staticmethod
    def _event_result(drawn_cards: list[dict], messages: list[str]) -> dict:
        return {
            "card": drawn_cards[0],
            "drawnCards": drawn_cards,
            "message": "Eveniment local: " + "; ".join(messages),
        }

    @staticmethod
    def cards_from_message(message: str | None) -> list[dict]:
        if not message:
            return []
        matches: list[tuple[int, dict]] = []
        for event in LOCAL_EVENTS:
            start = 0
            while True:
                index = message.find(event["title"], start)
                if index == -1:
                    break
                matches.append((index, event))
                start = index + len(event["title"])
        return [event for _, event in sorted(matches, key=lambda item: item[0])]

    @staticmethod
    def _draw_and_apply(player: GamePlayer, drawn_cards: list[dict], messages: list[str], allow_draw_two: bool) -> None:
        available_events = LOCAL_EVENTS if allow_draw_two else [event for event in LOCAL_EVENTS if event["type"] != "draw_two"]
        event = choice(available_events)
        drawn_cards.append(event)
        EventService._apply_event_effect(player, event, messages)
        if event["type"] == "draw_two" and allow_draw_two:
            for _ in range(2):
                EventService._draw_and_apply(player, drawn_cards, messages, allow_draw_two=False)

    @staticmethod
    def _apply_event_effect(player: GamePlayer, event: dict, messages: list[str]) -> None:
        if event["type"] == "reward":
            PaymentService.reward(player, event["value"])
            messages.append(f"{event['title']} +{event['value']} bani")
            return
        if event["type"] == "tax":
            PaymentService.pay_bank(player, event["value"])
            messages.append(f"{event['title']} -{event['value']} bani")
            return
        if event["type"] == "double_next_roll":
            player.skipped_turns = -1
            messages.append(f"{event['title']} urmatorul zar este dublu")
            return
        if event["type"] == "draw_two":
            messages.append(f"{event['title']} tragi 2 carti")
