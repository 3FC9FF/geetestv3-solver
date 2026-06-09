import hashlib, json, random, time






class Geetest:
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789()"
    masks = (7274496, 9483264, 19220, 235)
    
    @staticmethod
    def callback():
        return f"geetest_{int(time.time() * 1000)}"
    
    @staticmethod
    def parse_response(cb: str, resp: str):
        return json.loads(
            resp.split(cb + "(")[1].split(")")[0]
        )

    @staticmethod
    def userresponse(distance: int, challenge: str):
        n = challenge[-2:]
        r = []

        for ch in n:
            o = ord(ch)
            r.append(o - 87 if o > 57 else o - 48)

        n = 36 * r[0] + r[1]

        a = round(distance) + n
        groups = [[], [], [], [], []]
        seen = {}
        u = 0

        e = challenge[:-2]

        for s in e:
            if s not in seen:
                seen[s] = 1
                groups[u].append(s)
                u = 0 if u + 1 == 5 else u + 1

        f = a
        d = 4
        p = ""
        g = [1, 2, 5, 10, 50]

        while f > 0:
            if f - g[d] >= 0:
                h = int(random.random() * len(groups[d]))
                p += groups[d][h]
                f -= g[d]
            else:
                groups.pop(d)
                g.pop(d)
                d -= 1

        return p

    @staticmethod
    def generate_events(passtime: int):
        count = 300
        move_count = count - 3
        start_x = random.randint(180, 280)
        start_y = random.randint(420, 620)
        end_x = start_x + random.randint(180, 300)
        end_y = start_y - random.randint(130, 240)

        weights = []
        pause_slots = []
        if move_count > 20:
            pause_slots = [
                random.randint(move_count // 4, move_count // 2),
                random.randint(move_count // 2, move_count - 2),
            ]
        for index in range(1, move_count):
            weight = random.uniform(1.0, 7.0)
            if index in pause_slots:
                weight *= random.uniform(16.0, 42.0)
            weights.append(weight)

        time_budget = max(1, passtime - random.randint(80, 160))
        scale = time_budget / sum(weights) if weights else 1
        move_times = [max(1, int(weight * scale)) for weight in weights]

        events = [["move", [start_x, start_y], 0]]
        last_x = start_x
        last_y = start_y
        for index in range(1, move_count):
            progress = index / (move_count - 1)
            ease = progress * progress * (3 - 2 * progress)
            jitter = 1 - progress
            x = round(start_x + (end_x - start_x) * ease + random.uniform(-3, 3) * jitter)
            y = round(start_y + (end_y - start_y) * ease + random.uniform(-3, 3) * jitter)
            if index == move_count - 1:
                x = end_x
                y = end_y

            dx = x - last_x
            dy = y - last_y
            if dx == 0 and dy == 0 and index != move_count - 1:
                if abs(end_x - last_x) >= abs(end_y - last_y):
                    dx = 1 if end_x >= last_x else -1
                else:
                    dy = 1 if end_y >= last_y else -1
                x = last_x + dx
                y = last_y + dy

            events.append(["move", [dx, dy], move_times[index - 1]])
            last_x = x
            last_y = y

        events.append(["down", [0, 0], random.randint(20, 45)])
        events.append(["focus", 1])
        events.append(["up", [0, 0], random.randint(60, 120)])
        return events

    @staticmethod
    def custom_b64(text: str):
        data = [ord(char) for char in text]
        out = []
        tail = ""
        for index in range(0, len(data), 3):
            if index + 2 < len(data):
                block = (data[index] << 16) + (data[index + 1] << 8) + data[index + 2]
                masks = Geetest.masks
            else:
                rem = len(data) % 3
                if rem == 2:
                    block = (data[index] << 16) + (data[index + 1] << 8)
                    masks = Geetest.masks[:3]
                    tail = "."
                elif rem == 1:
                    block = data[index] << 16
                    masks = Geetest.masks[:2]
                    tail = ".."
                else:
                    continue

            for mask in masks:
                value = 0
                for bit in range(23, -1, -1):
                    if (mask >> bit) & 1:
                        value = (value << 1) + ((block >> bit) & 1)
                out.append(Geetest.alphabet[value] if 0 <= value < len(Geetest.alphabet) else ".")
        return "".join(out) + tail
