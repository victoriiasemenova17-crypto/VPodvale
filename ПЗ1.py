# P01. Клон украл мой меч
print("P01. Клон украл мой меч")

bag = ["меч"]
clone = bag
coins = 10
clone_coins = coins
clone.append("утка")
clone_coins += 5
print("bag:", bag)
print("bag is clone:", bag is clone)
print("coins:", coins, "clone_coins:", clone_coins)

def clone_inventory(items: list[str]) -> list[str]:
    return items.copy()

bag = ["меч"]
copy = clone_inventory(bag)
copy.append("утка")
assert bag == ["меч"]
assert copy == ["меч", "утка"]
assert copy is not bag

# P02. Босс с нулём здоровья
print("\nP02. Босс с нулём здоровья")

def boss_settings(config: dict) -> dict:
    return {
        "hp": 100 if config.get("hp") is None else config["hp"],
        "nickname": "Гоблин"
        if config.get("nickname") is None
        else config["nickname"],
        "friendly_fire": True
        if config.get("friendly_fire") is None
        else config["friendly_fire"]
    }

result = boss_settings({
    "hp": 0,
    "nickname": "",
    "friendly_fire": False
})
print(result)
assert result == {
    "hp": 0,
    "nickname": "",
    "friendly_fire": False
}
result = boss_settings({
    "hp": None,
    "debug": 42
})
print(result)
assert result == {
    "hp": 100,
    "nickname": "Гоблин",
    "friendly_fire": True
}

# P03. Портал открылся вчера
print("\nP03. Портал открылся вчера")

def portal_clock(seconds: int) -> tuple[int, int, int, int]:
    day, remainder = divmod(seconds, 86400)
    hour, remainder = divmod(remainder, 3600)
    minute, second = divmod(remainder, 60)

    return day, hour, minute, second
print("90061:", portal_clock(90061))
assert portal_clock(90061) == (1, 1, 1, 1)
print("-1:", portal_clock(-1))
assert portal_clock(-1) == (-1, 23, 59, 59)
print("0:", portal_clock(0))
assert portal_clock(0) == (0, 0, 0, 0)
print("-86400:", portal_clock(-86400))
assert portal_clock(-86400) == (-1, 0, 0, 0)

# P04. Посадка на астероид 0.3
print("\nP04. Посадка на астероид 0.3")

import math

def landing_hits(readings: list[float], target: float) -> list[int]:
    result = []

    for i, value in enumerate(readings):
        if math.isclose(
            value,
            target,
            rel_tol=1e-9,
            abs_tol=1e-12
        ):
            result.append(i)
    return result
result = landing_hits([0.1 + 0.2, 0.3001, 0.3], 0.3)
print("[0.1 + 0.2, 0.3001, 0.3] ->", result)
assert result == [0, 2]
result = landing_hits([1e-13, 1e-6], 0.0)
print("[1e-13, 1e-6], target=0 ->", result)
assert result == [0]
result = landing_hits([1e9 + 0.5, 1e9 + 2.0], 1e9)
print("[1e9 + 0.5, 1e9 + 2.0] ->", result)
assert result == [0]

# P05. Йожик и его двойник
print("\nP05. Йожик и его двойник")

import unicodedata

def unique_nicknames(names: list[str]) -> list[str]:
    result = []
    seen = set()

    for name in names:
        normalized = unicodedata.normalize(
            "NFC",
            name.strip().casefold()
        )
        if normalized and normalized not in seen:
            seen.add(normalized)
            result.append(normalized)
    return result
names = [
    " УТКА ",
    "утка",
    "И\u0306ожик",
    "ЙОЖИК",
    " "
]
result = unique_nicknames(names)
print("Исходные имена:", names)
print("Результат:", result)
assert result == ["утка", "йожик"]

# P06. Телеграмма с Марса
print("\nP06. Телеграмма с Марса")

def pack_message(text: str) -> bytes:
    payload = text.encode("utf-8")

    if len(payload) > 65535:
        raise ValueError("Сообщение слишком длинное")
    length = len(payload).to_bytes(
        2,
        byteorder="big"
    )
    return length + payload

def unpack_message(packet: bytes) -> str:
    if len(packet) < 2:
        raise ValueError("Неполный заголовок")

    length = int.from_bytes(
        packet[:2],
        byteorder="big"
    )
    payload = packet[2:]
    if len(payload) != length:
        raise ValueError("Длина сообщения не совпадает")
    return payload.decode("utf-8")
packet = pack_message("кот")
print('pack_message("кот").hex():', packet.hex())
assert packet.hex() == "0006d0bad0bed182"
text = unpack_message(bytes.fromhex("0006d0bad0bed182"))
print("Распакованное сообщение:", text)
assert text == "кот"
packet = pack_message("")
print('pack_message(""):', packet)
assert packet == b"\x00\x00"

# P07. Сапёр с общими строками
print("\nP07. Сапёр с общими строками")

field_map = [["."] * 3] * 2
field_map[0][1] = "*"
print(field_map)

def minefield(rows, cols, mines):
    field = [["."] * cols for _ in range(rows)]

    for row, col in mines:
        field[row][col] = "*"
    return field
result = minefield(2, 3, [(0, 1)])
print("minefield(2, 3, [(0, 1)]):")
print(result)
assert result == [
    [".", "*", "."],
    [".", ".", "."]
]
result = minefield(0, 3, [])
print("minefield(0, 3, []):", result)
assert result == []
result = minefield(2, 0, [])
print("minefield(2, 0, []):", result)
assert result == [[], []]

# P08. Битва мемов: утка против кота
print("\nP08. Битва мемов")

def meme_rating(votes: list[str]) -> list[tuple[str, int]]:
    counts = {}
    for vote in votes:
        counts[vote] = counts.get(vote, 0) + 1
    return sorted(
        counts.items(),
        key=lambda item: -item[1]
    )
result = meme_rating([
    "утка",
    "кот",
    "утка",
    "гусь",
    "кот"
])
print("Рейтинг:", result)
assert result == [
    ("утка", 2),
    ("кот", 2),
    ("гусь", 1)
]
result = meme_rating(["z", "a"])
print('["z", "a"] ->', result)
assert result == [
    ("z", 1),
    ("a", 1)
]
result = meme_rating([])
print(result)
assert result == []

# P09. Читер с тремя паспортами
print("\nP09. Читер с тремя паспортами")
passports = {
    True: "утка",
    1: "гусь",
    1.0: "дракон"
}
print("len(passports):", len(passports))
print("passports[True]:", passports[True])

def typed_counts(values) -> dict:
    result = {}

    for value in values:
        key = (type(value), value)
        result[key] = result.get(key, 0) + 1
    return result
result = typed_counts([
    True,
    1,
    1.0,
    "1",
    False,
    0,
    True
])
print("typed_counts:", result)
assert len(result) == 6
assert result[(bool, True)] == 2
assert result[(int, 1)] == 1
assert result[(float, 1.0)] == 1
assert result[(str, "1")] == 1

# P10. В рейд опять не взяли барда
print("\nP10. В рейд опять не взяли барда")

def raid_audit(alpha, beta, required):
    both = alpha & beta
    exactly_one = alpha ^ beta
    missing = required - (alpha | beta)
    return (
        frozenset(both),
        frozenset(exactly_one),
        frozenset(missing)
    )

result = raid_audit(
    {"танк", "маг"},
    {"маг", "лекарь"},
    {"танк", "лекарь", "бард"}
)
print("Результат:", result)
assert result == (
    frozenset({"маг"}),
    frozenset({"танк", "лекарь"}),
    frozenset({"бард"})
)
cache = {
    result: "состав проверен"
}
assert cache[result] == "состав проверен"

# P11. Генератор устал и ушёл
print("\nP11. Генератор устал и ушёл")

from typing import Iterable


values = iter([3, -1, 4])
total = sum(values)
count = len(list(values))
print("total =", total)
print("count =", count)
def energy_report(
    values: Iterable[int]
) -> tuple[int, int, float | None]:
    count = 0
    total = 0
    for value in values:
        count += 1
        total += value
    if count == 0:
        return 0, 0, None
    return count, total, total / count
stream = iter([3, -1, 4])
result = energy_report(stream)
print("energy_report(iter([3, -1, 4])):", result)
assert result == (3, 6, 2.0)
assert list(stream) == []
print(list(stream))

# P12. Лицензия на боевой клич
print("\nP12. Лицензия на боевой клич")

class CryMeta(type):
    def __new__(mcls, name, bases, namespace, **kwargs):
        if namespace.get("abstract") is True:
            return super().__new__(
                mcls,
                name,
                bases,
                namespace,
                **kwargs
            )

        if "battle_cry" not in namespace:
            raise TypeError(
                f"{name} must define battle_cry"
            )
        cry = namespace["battle_cry"]
        if not isinstance(cry, str) or not cry.strip():
            raise TypeError(
                f"{name}.battle_cry must be a non-empty string"
            )
        return super().__new__(
            mcls,
            name,
            bases,
            namespace,
            **kwargs
        )

class Boss(metaclass=CryMeta):
    abstract = True

class Dragon(Boss):
    battle_cry = "Верните мои дедлайны!"

print("type(Dragon) is CryMeta:", type(Dragon) is CryMeta)
assert type(Dragon) is CryMeta
dragon = Dragon()
print("type(Dragon()) is Dragon:", type(dragon) is Dragon)
assert type(Dragon()) is Dragon
print("Dragon.battle_cry:", Dragon.battle_cry)

try:
    class Silent(Dragon):
        pass
    assert False
except TypeError:
    print("Silent без battle_cry: ok")
