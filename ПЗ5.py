#Задача 1
print("\nЗадача 1")

import os

def count_coins(path):
    with open(path, encoding="utf-8") as file:
        total = 0
        for line in file:
            if line.strip():
                total += int(line)
        return total

with open("coins.txt", "w", encoding="utf-8") as f:
    f.write("120\n80\n\n   \n50\n")

with open("empty.txt", "w", encoding="utf-8") as f:
    f.write("")

with open("negative.txt", "w", encoding="utf-8") as f:
    f.write("  100  \n -250 \n 50 \n")

with open("broken_coins.txt", "w", encoding="utf-8") as f:
    f.write("120\nпотом посчитаю\n50\n")

print("Сумма coins.txt:", count_coins("coins.txt"))
print("Сумма empty.txt:", count_coins("empty.txt"))
print("Сумма negative.txt:", count_coins("negative.txt"))

try:
    count_coins("broken_coins.txt")
except ValueError as e:
    print("Перехвачен ValueError: в файле встретилось не число ->", e)

try:
    count_coins("no_such_file.txt")
except FileNotFoundError as e:
    print("Перехвачен FileNotFoundError: файл не найден ->", e)

with open("coins.txt", encoding="utf-8") as f1:
    val = int(f1.readline())
print("Опыт 1 (обычный выход), f1.closed:", f1.closed)

try:
    with open("coins.txt", encoding="utf-8") as f2:
        int("ой")
except ValueError:
    print("Опыт 2 (ошибка int('ой')), f2.closed:", f2.closed)

for p in ("coins.txt", "empty.txt", "negative.txt", "broken_coins.txt"):
    if os.path.exists(p):
        os.remove(p)


#Задача 2
print("\nЗадача 2")

class LabDoor:
    def __init__(self, name, log):
        self.name = name
        self.log = log
        self.is_open = False

    def __enter__(self):
        if self.is_open:
            raise RuntimeError(f"Дверь {self.name} уже открыта")
        self.is_open = True
        self.log.append(f"open:{self.name}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.is_open = False
        self.log.append(f"close:{self.name}")
        return False

log1 = []
door_a = LabDoor("A", log1)
with door_a as d:
    print("Внутри блока door_a.is_open:", d.is_open)
with door_a as d:
    pass
print("Два входа подряд, door_a.is_open:", door_a.is_open, "Журнал:", log1)

log2 = []
door_a2 = LabDoor("A", log2)
door_b2 = LabDoor("B", log2)
try:
    with door_a2:
        with door_b2:
            raise ValueError("Рассыпали печенье")
except ValueError as e:
    print("Поймана ошибка из вложенной двери:", e)
print("Состояние A и B:", door_a2.is_open, door_b2.is_open, "Журнал:", log2)

log3 = []
door_self = LabDoor("A", log3)
try:
    with door_self:
        with door_self:
            pass
except RuntimeError as e:
    print("Повторный вход в ту же открытую дверь:", e)
print("Состояние после RuntimeError:", door_self.is_open, "Журнал:", log3)


#Задача 3
print("\nЗадача 3")

from contextlib import contextmanager

@contextmanager
def temporary_settings(settings, **changes):
    sentinel = object()
    old_values = {k: settings.get(k, sentinel) for k in changes}
    settings.update(changes)
    try:
        yield settings
    finally:
        for k, old_val in old_values.items():
            if old_val is sentinel:
                settings.pop(k, None)
            else:
                settings[k] = old_val

settings = {"sound": 70, "mode": "normal", "Nullable": None}
with temporary_settings(settings, sound=0, invisible=True, Nullable="set") as active:
    print("Тот же объект:", active is settings, "Настройки внутри:", active)
    settings["coins"] = 10
    del settings["invisible"]
print("Настройки после выхода:", settings)

trace = [settings["sound"]]
with temporary_settings(settings, sound=0):
    trace.append(settings["sound"])
    with temporary_settings(settings, sound=10):
        trace.append(settings["sound"])
    trace.append(settings["sound"])
trace.append(settings["sound"])
print("Цепочка вложенных изменений sound:", trace)

try:
    with temporary_settings(settings, sound=999, mode="boss"):
        raise ValueError("Игра упала")
except ValueError as e:
    print("После ошибки ValueError:", e, "Настройки:", settings)


#Задача 4
print("\nЗадача 4")

import io
import os
from pathlib import Path
from contextlib import nullcontext

def event_log(target):
    if isinstance(target, (str, Path)):
        return open(target, "a", encoding="utf-8")
    return nullcontext(target)

def write_event(target, message):
    with event_log(target) as stream:
        stream.write(message + "\n")

with open("events.txt", "w", encoding="utf-8") as f:
    f.write("Старт\n")

write_event("events.txt", "Финиш")
write_event(Path("events.txt"), "После титров")
with open("events.txt", encoding="utf-8") as f:
    print("Содержимое events.txt:", repr(f.read()))

buffer = io.StringIO()
write_event(buffer, "Кот вошёл в чат")
print("StringIO закрыт?:", buffer.closed, "Содержимое:", repr(buffer.getvalue()))

try:
    with event_log("events.txt") as f_stream:
        raise ValueError("Сбой при записи в файл")
except ValueError:
    print("При ошибке файл по пути закрыт?:", f_stream.closed)

try:
    with event_log(buffer) as b_stream:
        raise ValueError("Сбой при записи в буфер")
except ValueError:
    print("При ошибке внешний StringIO закрыт?:", b_stream.closed)

if os.path.exists("events.txt"):
    os.remove("events.txt")


#Задача 5
print("\nЗадача 5")

import os
from contextlib import ExitStack

opened_handles = []

def merge_scrolls(paths, destination):
    opened_handles.clear()
    with ExitStack() as stack:
        in_files = []
        for p in paths:
            f = stack.enter_context(open(p, "r", encoding="utf-8"))
            in_files.append(f)
            opened_handles.append(f)
        out_file = stack.enter_context(open(destination, "w", encoding="utf-8"))
        opened_handles.append(out_file)
        for f in in_files:
            out_file.write(f.read())

with open("a.txt", "w", encoding="utf-8") as f:
    f.write("Меч +1\n")
with open("b.txt", "w", encoding="utf-8") as f:
    f.write("Печенье +2\n")
with open("all.txt", "w", encoding="utf-8") as f:
    f.write("Вчерашняя сводка\n")

merge_scrolls(["a.txt", "b.txt"], "all.txt")
with open("all.txt", encoding="utf-8") as f:
    print("Успешное слияние:", repr(f.read()))
print("Все файлы после слияния закрыты?:", all(h.closed for h in opened_handles))

try:
    merge_scrolls(["a.txt", "dragon_ate_me.txt"], "all.txt")
except FileNotFoundError as e:
    print("Перехвачено отсутствие свитка:", e)

with open("all.txt", encoding="utf-8") as f:
    print("Сводка сохранилась после ошибки?:", repr(f.read()))
print("Первый открытый файл закрыт после ошибки?:", all(h.closed for h in opened_handles))

merge_scrolls([], "all.txt")
with open("all.txt", encoding="utf-8") as f:
    print("Пустой список путей (файл очищен):", repr(f.read()))

for p in ("a.txt", "b.txt", "all.txt"):
    if os.path.exists(p):
        os.remove(p)


#Задача 6
print("\nЗадача 6")

import os
import sqlite3
from contextlib import closing

def init_db(db_path):
    if os.path.exists(db_path):
        os.remove(db_path)
    with closing(sqlite3.connect(db_path)) as con:
        with con:
            con.execute("CREATE TABLE tickets (seat TEXT PRIMARY KEY, name TEXT NOT NULL)")
            con.execute("INSERT INTO tickets VALUES ('A1', 'Капитан')")

def read_tickets(db_path):
    with closing(sqlite3.connect(db_path)) as con:
        return con.execute("SELECT seat, name FROM tickets ORDER BY seat").fetchall()

def book_trip(db_path, bookings):
    with closing(sqlite3.connect(db_path)) as con:
        with con:
            con.executemany("INSERT INTO tickets (seat, name) VALUES (?, ?)", bookings)

db_file = "ship.db"

init_db(db_file)
book_trip(db_file, [("A2", "Кот"), ("A3", "Робот")])
print("Билеты после успешной брони:", read_tickets(db_file))

init_db(db_file)
try:
    book_trip(db_file, [("A2", "Кот"), ("A1", "Пират")])
except sqlite3.IntegrityError as e:
    print("Конфликт мест (IntegrityError):", e)
print("Билеты после отката транзакции:", read_tickets(db_file))

init_db(db_file)
try:
    book_trip(db_file, [("A2", "Кот"), ("A3", None)])
except sqlite3.IntegrityError as e:
    print("Ошибка NOT NULL (IntegrityError):", e)
print("Билеты после ошибки с None:", read_tickets(db_file))

if os.path.exists(db_file):
    os.remove(db_file)


#Задача 7
print("\nЗадача 7")

import os
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import contextmanager

@contextmanager
def draft_report(path):
    target_path = Path(path)
    with TemporaryDirectory(dir=target_path.parent) as tmp_dir:
        draft_path = Path(tmp_dir) / "draft.tmp"
        with open(draft_path, "w", encoding="utf-8") as file:
            yield file
        os.replace(draft_path, target_path)

report_file = "report.txt"
if os.path.exists(report_file):
    os.remove(report_file)

with draft_report(report_file) as f:
    draft_name = f.name
    f.write("Старая версия\n")

with open(report_file, encoding="utf-8") as res:
    print("Создан отчёт:", repr(res.read()))
print("Черновик закрыт?:", f.closed, "Временная папка удалена?:", not os.path.exists(os.path.dirname(draft_name)))

try:
    with draft_report(report_file) as f2:
        draft_name2 = f2.name
        f2.write("Только начало...")
        raise ValueError("Писарь ушёл на обед")
except ValueError as e:
    print("Ошибка при записи черновика:", e)

with open(report_file, encoding="utf-8") as res:
    print("Отчёт после сбоя не пострадал:", repr(res.read()))
print("Черновик 2 закрыт?:", f2.closed, "Временная папка 2 удалена?:", not os.path.exists(os.path.dirname(draft_name2)))

if os.path.exists(report_file):
    os.remove(report_file)


#Задача 8
print("\nЗадача 8")

import sys
import subprocess

FAST = "print(42)"
BROKEN = "raise SystemExit(7)"
SLEEPY = "import time; time.sleep(30)"

last_proc = None

def run_robot(code, timeout):
    global last_proc
    cmd = [sys.executable, "-c", code]
    with subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8"
    ) as proc:
        last_proc = proc
        try:
            stdout, stderr = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate()
            raise
        if proc.returncode != 0:
            raise subprocess.CalledProcessError(proc.returncode, cmd, output=stdout, stderr=stderr)
        return stdout

out = run_robot(FAST, timeout=3)
print("Успешный запуск:", repr(out), "poll():", last_proc.poll(), "потоки закрыты:", last_proc.stdout.closed and last_proc.stderr.closed)

try:
    run_robot(BROKEN, timeout=3)
except subprocess.CalledProcessError as e:
    print("Ненулевой код возврата:", e.returncode, "poll():", last_proc.poll(), "потоки закрыты:", last_proc.stdout.closed and last_proc.stderr.closed)

try:
    run_robot(SLEEPY, timeout=0.2)
except subprocess.TimeoutExpired as e:
    print("Тайм-аут перехвачен:", e, "poll():", last_proc.poll(), "потоки закрыты:", last_proc.stdout.closed and last_proc.stderr.closed)

big_out = run_robot('print("x" * 1000000)', timeout=3)
print("Длина большого вывода:", len(big_out))


#Задача 9
print("\nЗадача 9")

import asyncio
from contextlib import asynccontextmanager

@asynccontextmanager
async def portal(log):
    await asyncio.sleep(0)
    gate = {"open": True}
    log.append("open")
    try:
        yield gate
    finally:
        await asyncio.sleep(0)
        gate["open"] = False
        log.append("close")

async def visitor(log, ready):
    async with portal(log) as gate:
        assert gate["open"]
        log.append("work")
        ready.set()
        await asyncio.Event().wait()

async def main():
    log1 = []
    async with portal(log1) as g1:
        log1.append("work")
    print("Обычный выход -> log:", log1, "gate['open']:", g1["open"])

    log2 = []
    g2 = None
    try:
        async with portal(log2) as g:
            g2 = g
            log2.append("work")
            raise ValueError("Монстр в портале")
    except ValueError as e:
        print("Выход по ошибке ->", e, "log:", log2, "gate['open']:", g2["open"])

    log3 = []
    ready3 = asyncio.Event()
    task = asyncio.create_task(visitor(log3, ready3))
    await ready3.wait()
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
    print("Отмена задачи -> log:", log3, "task.cancelled():", task.cancelled())

    log_a, log_b = [], []
    ready_a, ready_b = asyncio.Event(), asyncio.Event()
    task_a = asyncio.create_task(visitor(log_a, ready_a))
    task_b = asyncio.create_task(visitor(log_b, ready_b))
    await ready_a.wait()
    await ready_b.wait()

    task_a.cancel()
    try:
        await task_a
    except asyncio.CancelledError:
        pass
    print("Два посетителя (первый отменён) -> log_a:", log_a, "log_b (ещё открыт):", log_b)

    task_b.cancel()
    try:
        await task_b
    except asyncio.CancelledError:
        pass
    print("Два посетителя (второй тоже отменён) -> log_b:", log_b)

asyncio.run(main())

