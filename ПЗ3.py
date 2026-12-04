import asyncio
import time


# P01
async def brew(name, delay):
    print(f"Готовится {name}")
    await asyncio.sleep(delay)
    print(f"{name} готов")
    return name


async def make_order(order, concurrent=False):
    if concurrent:
        tasks = [asyncio.create_task(brew(name, delay)) for name, delay in order]
        return await asyncio.gather(*tasks)
    result = []
    for name, delay in order:
        result.append(await brew(name, delay))
    return result


async def p01():
    order = [("эспрессо", 0.3), ("чай", 0.2), ("какао", 0.4)]
    start = time.perf_counter()
    await make_order(order)
    sequential = time.perf_counter() - start
    start = time.perf_counter()
    await make_order(order, concurrent=True)
    concurrent = time.perf_counter() - start
    print("P01:", sequential, concurrent)


# P02
async def scout(name, delay, gold, finished):
    await asyncio.sleep(delay)
    finished.append(name)
    return name, gold


async def collect_report(routes):
    finished = []
    report = await asyncio.gather(
        *(scout(name, delay, gold, finished) for name, delay, gold in routes)
    )
    return report, finished


async def p02():
    routes = [("Борис", 0.30, 40), ("Кот", 0.05, 7), ("Зоя", 0.15, 25)]
    print("P02:", await collect_report(routes))
    finished = []
    task = asyncio.create_task(scout("Кот", 0.01, 7, finished))
    await task
    await task
    print("P02 Task:", finished)


# P03
async def teleport_all(passengers, limit=3):
    if limit < 1:
        raise ValueError("limit должен быть не меньше 1")
    semaphore = asyncio.Semaphore(limit)
    arrived = [None] * len(passengers)
    active = 0
    peak = 0

    async def teleport(index, passenger):
        nonlocal active, peak
        async with semaphore:
            active += 1
            peak = max(peak, active)
            try:
                await asyncio.sleep(0.1)
                arrived[index] = passenger
            finally:
                active -= 1

    await asyncio.gather(
        *(teleport(i, passenger) for i, passenger in enumerate(passengers))
    )
    return arrived, peak


async def p03():
    passengers = [f"Гоблин-{i}" for i in range(1, 9)]
    print("P03:", await teleport_all(passengers, 3))
    print("P03 limit=1:", await teleport_all(["Шаман"], 1))
    print("P03 empty:", await teleport_all([], 3))


# P04
async def probe(name, delay, mode):
    await asyncio.sleep(delay)
    if mode == "ok":
        return "pong"
    if mode == "error":
        raise ConnectionError(name)


async def check_one(service, timeout=0.2):
    name, delay, mode = service
    try:
        async with asyncio.timeout(timeout):
            await probe(name, delay, mode)
        return name, "OK"
    except TimeoutError:
        return name, "TIMEOUT"
    except ConnectionError:
        return name, "ERROR"


async def audit(services, timeout=0.2):
    return await asyncio.gather(
        *(check_one(service, timeout) for service in services)
    )


async def p04():
    services = [("сайт", 0.05, "ok"), ("оракул", 1.00, "ok"), ("почта", 0.03, "error")]
    print("P04:", await audit(services))


# P05
scenarios = {
    "сундук": ["temporary", "temporary", "ok"],
    "замок": ["forbidden"],
    "мост": ["temporary", "temporary", "temporary"],
}
attempt_log = {}


async def request(name, attempt):
    await asyncio.sleep(0.03)
    answers = scenarios[name]
    answer = answers[min(attempt - 1, len(answers) - 1)]
    attempt_log.setdefault(name, []).append(attempt)
    if answer == "ok":
        return "добыча: " + name
    if answer == "temporary":
        raise ConnectionError(name)
    if answer == "forbidden":
        raise PermissionError(name)


async def retry(name, attempts=3, base_delay=0.05):
    if attempts < 1:
        raise ValueError("attempts должен быть не меньше 1")
    for attempt in range(1, attempts + 1):
        try:
            return await request(name, attempt)
        except ConnectionError:
            if attempt == attempts:
                raise
            await asyncio.sleep(base_delay * (2 ** (attempt - 1)))


async def p05():
    for name in ("сундук", "замок", "мост"):
        attempt_log[name] = []
        try:
            print("P05:", name, await retry(name))
        except (ConnectionError, PermissionError) as error:
            print("P05:", name, type(error).__name__, attempt_log[name])


# P06
def stamp_report():
    time.sleep(0.6)
    return "справка: дракон жив"


async def pulse():
    for number in range(6):
        print("пульс", number)
        await asyncio.sleep(0.1)


async def p06_blocking():
    start = time.perf_counter()
    pulse_task = asyncio.create_task(pulse())
    report = stamp_report()
    print(report)
    await pulse_task
    print("P06 blocking time:", time.perf_counter() - start)


async def p06_nonblocking():
    start = time.perf_counter()
    pulse_task = asyncio.create_task(pulse())
    report = await asyncio.to_thread(stamp_report)
    print(report)
    await pulse_task
    print("P06 to_thread time:", time.perf_counter() - start)


# P07
async def prepare(name, delay, fail, started, cleaned):
    started.append(name)
    try:
        await asyncio.sleep(delay)
        if fail:
            raise RuntimeError(f"{name}: ошибка подготовки")
        return name
    finally:
        cleaned.append(name)


async def run_raid(members):
    started = []
    cleaned = []
    tasks = []
    errors = []
    try:
        async with asyncio.TaskGroup() as group:
            for name, delay, fail in members:
                tasks.append(group.create_task(prepare(name, delay, fail, started, cleaned)))
    except* RuntimeError as group_errors:
        errors.extend(str(error) for error in group_errors.exceptions)
    if errors:
        return {"started": started, "cleaned": cleaned, "errors": errors}
    return {"results": [task.result() for task in tasks], "started": started, "cleaned": cleaned}


async def p07():
    members = [("маг", 0.4, False), ("танк", 0.1, True), ("лекарь", 0.6, False)]
    print("P07 error:", await run_raid(members))
    print("P07 success:", await run_raid([(n, d, False) for n, d, _ in members]))


# P08
tickets = 1


async def buy():
    global tickets
    if tickets == 0:
        return False
    await asyncio.sleep(0)
    tickets -= 1
    return True


class TicketOffice:
    def __init__(self, tickets):
        if not isinstance(tickets, int) or tickets < 0:
            raise ValueError("число билетов должно быть целым неотрицательным")
        self.tickets = tickets
        self.lock = asyncio.Lock()

    async def buy(self):
        async with self.lock:
            if self.tickets == 0:
                return False
            await asyncio.sleep(0)
            self.tickets -= 1
            return True


async def p08():
    global tickets
    tickets = 1
    print("P08 broken:", await asyncio.gather(buy(), buy()), "tickets:", tickets)
    office = TicketOffice(5)
    results = await asyncio.gather(*(office.buy() for _ in range(20)))
    print("P08 fixed:", sum(results), "tickets:", office.tickets)


# P09
STOP = object()


async def parcels(n):
    for number in range(1, n + 1):
        await asyncio.sleep(0.01)
        yield number


async def deliver(number):
    await asyncio.sleep(0.05)
    if number % 5 == 0:
        raise ValueError("посылка шипит")
    return "OK"


async def dispatch(n, workers=2, capacity=3):
    queue = asyncio.Queue(maxsize=capacity)
    result = {}

    async def worker():
        while True:
            item = await queue.get()
            try:
                if item is STOP:
                    return
                try:
                    await deliver(item)
                    result[item] = "OK"
                except ValueError:
                    result[item] = "ERROR"
            finally:
                queue.task_done()

    async with asyncio.TaskGroup() as group:
        for _ in range(workers):
            group.create_task(worker())
        async for number in parcels(n):
            await queue.put(number)
        for _ in range(workers):
            await queue.put(STOP)
        await queue.join()
    return result


async def p09():
    print("P09:", await dispatch(12))
    print("P09 empty:", await dispatch(0))


async def main():
    await p01()
    await p02()
    await p03()
    await p04()
    await p05()
    await p06_blocking()
    await p06_nonblocking()
    await p07()
    await p08()
    await p09()


if __name__ == "__main__":
    asyncio.run(main())
