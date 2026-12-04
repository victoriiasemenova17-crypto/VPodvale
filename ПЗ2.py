import itertools
import contextlib
import os

# P01 Дракон съел итератор
def loot_report(items):
    count = 0
    total = 0
    for item in items:
        count += 1
        total += item
    return count, total


print("--- Задание P01 ---")
print(loot_report(iter([5, 10, 20])))
print(loot_report(x * 2 for x in range(3)))
print(loot_report(iter([])))

# P02 Абонемент в подземелье
class DungeonIterator:
    def __init__(self, rooms):
        self._rooms = rooms
        self._index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self._index >= len(self._rooms):
            raise StopIteration
        room = self._rooms[self._index]
        self._index += 1
        return room


class Dungeon:
    def __init__(self, rooms):
        self._rooms = tuple(rooms)

    def __iter__(self):
        return DungeonIterator(self._rooms)


print("\n--- Задание P02 ---")
dungeon = Dungeon(["скелет", "сундук", "выход"])
a, b = iter(dungeon), iter(dungeon)
print(next(a))
print(next(a))
print(next(b))
print(list(a))
print(list(b))
print(iter(a) is a)

# P03 Лутбокс без дна
def loot_stream(items):
    if not items:
        raise ValueError("Лутбокс пуст")

    number = 1
    while True:
        for item in items:
            yield number, item
            number += 1


print("\n--- Задание P03 ---")
g = loot_stream(("меч", "утка"))
print(list(itertools.islice(g, 5)))
print(next(g))

# P04 Космопорт ищет аварии
def parse_alert(line):
    parts = line.split()
    if len(parts) == 2 and parts[0] == "ALERT":
        try:
            value = int(parts[1])
            if value >= 0:
                return value
        except ValueError:
            pass
    return None


def first_alerts(lines, limit):
    if limit < 0:
        raise ValueError("Лимит не может быть отрицательным")
    if limit == 0:
        return

    count = 0
    for line in lines:
        parsed_value = parse_alert(line)
        if parsed_value is not None and parsed_value >= 100:
            yield parsed_value
            count += 1
            if count >= limit:
                break


print("\n--- Задание P04 ---")
source = iter(["INFO 999", "ALERT ???", "ALERT 80", "ALERT 140", "ALERT 210", "ALERT 999"])
print(list(first_alerts(source, 2)))
print(next(source))
print(parse_alert("ALERT 0"))
print(parse_alert("ALERT -5"))

# P05 Пельмени партиями
def batches(items, size):
    if size <= 0:
        raise ValueError("Размер партии должен быть положительным")

    iterator = iter(items)
    while True:
        batch = tuple(itertools.islice(iterator, size))
        if not batch:
            break
        yield batch


print("\n--- Задание P05 ---")
print(list(batches(iter([1, 2, 3, 4, 5]), 2)))
print(list(batches([None, 0, None], 2)))
source = iter([10, 20, 30])
print(next(batches(source, 2)))
print(next(source))

# P06 Датчик настроения кота
def mood_runs(moods):
    for mood, group in itertools.groupby(moods):
        yield mood, sum(1 for _ in group)


print("\n--- Задание P06 ---")
moods = iter(["спит", "спит", "орёт", "ест", "ест", "спит"])
print(list(mood_runs(moods)))
print(list(mood_runs(["ест", "ест", "ест"])))

# P07 Файл ушёл на обед
def clean_lines(path):
    with open(path, encoding="utf-8") as file_source:
        for line in file_source:
            stripped_line = line.strip()
            if stripped_line:
                yield stripped_line


def first_line(path):
    with contextlib.closing(clean_lines(path)) as gen:
        for line in gen:
            return line
    return None


print("\n--- Задание P07 ---")
with open("clues.txt", "w", encoding="utf-8") as f:
    f.write(" утка \n\nследов нет\n")

print(list(clean_lines("clues.txt")))
print(first_line("clues.txt"))

os.remove("clues.txt")

# P08 Рейд с бухгалтерией
def room_loot(items):
    count = 0
    for item in items:
        yield item
        count += 1
    return count


def raid(raid_rooms):
    total_loot = 0
    for room in raid_rooms:
        total_loot += yield from room_loot(room)
    yield f"Итого: {total_loot}"


print("\n--- Задание P08 ---")
rooms_iter = iter([iter(["меч", "утка"]), iter([]), iter(["щит"])])
print(list(raid(rooms_iter)))
print(list(raid([])))
print(list(room_loot(["утка"])))

# P09 Копилка с характером
def piggy_bank(start=0):
    balance = start
    while True:
        received = yield balance
        if received == "stop":
            return balance
        if isinstance(received, int):
            if balance + received >= 0:
                balance += received


print("\n--- Задание P09 ---")
bank = piggy_bank(5)
print(next(bank))
print(bank.send(10))
print(bank.send(-20))
print(bank.send(-4))
print(next(bank))
try:
    bank.send("stop")
except StopIteration as e:
    print(f"Финальный баланс (из StopIteration): {e.value}")
