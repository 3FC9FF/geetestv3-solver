import json
import os
import secrets
from random import randint, uniform
from Crypto.Cipher import AES
from solve.geetest.v3.lib.utils import Geetest


class Encryptor:
    rsa_n = int(
        "00C1E3934D1614465B33053E7F48EE4EC87B14B95EF88947713D25EECBFF7E74C7977D02"
        "DC1D9451F79DD5D1C10C29ACB6A9B4D6FB7D0A0279B6719E1772565F09AF627715919221"
        "AEF91899CAE08C0D686D748B20A3603BE2318CA6BC2B59706592A9219D0BF05C9F65023"
        "A21D2330807252AE0066D59CEEFA5F2748EA80BAB81",
        16,
    )
    rsa_e = 0x10001
    rsa_size = (rsa_n.bit_length() + 7) // 8

    def __init__(self):
        self.aeskey = "".join(f"{secrets.randbits(16):04x}" for _ in range(4))

    def encrypt(self, payload: dict, append_rsa=True):
        data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        padding = 16 - len(data) % 16
        cipher = AES.new(self.aeskey.encode("utf-8"), AES.MODE_CBC, b"0000000000000000")
        encrypted = cipher.encrypt(data + bytes([padding]) * padding)
        encrypted = self.base64(encrypted)
        return encrypted + self.rsa() if append_rsa else encrypted

    def base64(self, data):
        out = []
        tail = ""
        data = bytes(data)
        for index in range(0, len(data), 3):
            if index + 2 < len(data):
                block = (data[index] << 16) + (data[index + 1] << 8) + data[index + 2]
                use_masks = (7274496, 9483264, 19220, 235)
            else:
                rem = len(data) % 3
                if rem == 2:
                    block = (data[index] << 16) + (data[index + 1] << 8)
                    use_masks = (7274496, 9483264, 19220)
                    tail = "."
                elif rem == 1:
                    block = data[index] << 16
                    use_masks = (7274496, 9483264)
                    tail = ".."
                else:
                    continue

            for mask in use_masks:
                value = 0
                for bit in range(23, -1, -1):
                    if (mask >> bit) & 1:
                        value = (value << 1) + ((block >> bit) & 1)
                out.append("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789()"[value] if 0 <= value < 64 else ".")
        return "".join(out) + tail

    def rsa(self):
        msg = self.aeskey.encode("utf-8")
        if self.rsa_size < len(msg) + 11:
            raise ValueError("message too long for RSA")

        while True:
            ps = bytearray()
            while len(ps) < self.rsa_size - len(msg) - 3:
                ps.extend(byte for byte in os.urandom(self.rsa_size - len(msg) - 3 - len(ps)) if byte)
            padded = b"\x00\x02" + bytes(ps) + b"\x00" + msg
            out = format(pow(int.from_bytes(padded, "big"), self.rsa_e, self.rsa_n), "x")
            if len(out) % 2:
                out = "0" + out
            if len(out) == self.rsa_size * 2:
                return out
    
    def encode_tt(self, passtime: int, c: str, s: str):
        event_ids = {name: index for index, name in enumerate(("move", "down", "up", "scroll", "focus", "blur", "unload", "unknown"))}
        event_types = []
        times = []
        xs = []
        ys = []
        events = Geetest.generate_events(passtime)
        for event in events:
            event_type = event[0]
            event_types.append(event_type)
            if event_type in ("move", "down", "up", "scroll"):
                xs.append(event[1][0])
                ys.append(event[1][1])
                times.append(event[2])
            else:
                times.append(event[1])

        type_bits = f"{32768 | len(event_types):016b}"
        index = 0
        while index < len(event_types):
            event_type = event_types[index]
            repeat = 0
            while repeat < 16 and index + repeat + 1 < len(event_types) and event_types[index + repeat + 1] == event_type:
                repeat += 1
            value = event_ids.get(event_type, event_ids["unknown"])
            type_bits += f"{8 | value:04b}{repeat - 1:04b}" if repeat else f"{value:04b}"
            index += repeat + 1

        number_bits = ""
        for values, signed in ((times, False), (xs, True), (ys, True)):
            clipped = [32767 if value > 32767 else -32767 if value < -32767 else value for value in values]
            packed = []
            index = 0
            while index < len(clipped):
                repeat = 1
                value = clipped[index]
                magnitude = abs(value)
                while index + repeat < len(clipped) and clipped[index + repeat] == value and magnitude < 127 and repeat < 127:
                    repeat += 1
                if repeat > 1:
                    packed.append((49152 if value < 0 else 32768) | repeat << 7 | magnitude)
                else:
                    packed.append(value)
                index += repeat

            widths = []
            magnitudes = []
            signs = []
            for value in packed:
                magnitude = abs(value)
                width = max(1, len(f"{magnitude:x}"))
                widths.append(f"{width - 1:02b}")
                magnitudes.append(f"{magnitude:0{width * 4}b}")
                if signed and value and value >> 15 != 1:
                    signs.append("1" if value < 0 else "0")
            number_bits += f"{32768 | len(packed):016b}" + "".join(widths) + "".join(magnitudes) + "".join(signs)

        bits = type_bits + number_bits
        if len(bits) % 6:
            bits += "0" * (6 - len(bits) % 6)
        tt = "".join("()*,-./0123456789:?@ABCDEFGHIJKLMNOPQRSTUVWXYZ_abcdefghijklmnopqrstuvwxyz~"[int(bits[index:index + 6], 2)] for index in range(0, len(bits), 6))
        if c and s:
            base_len = len(tt)
            for index in range(0, len(s), 2):
                value = int(s[index:index + 2], 16)
                position = (c[0] * value * value + c[2] * value + c[4]) % base_len
                tt = tt[:position] + chr(value) + tt[position:]
        return tt

    def encode_aa(self, distance: int, c: list, s: str, passtime: int):
        start_x = randint(32, 44)
        start_y = randint(36, 48)
        end_x = distance
        end_y = randint(3, 8)
        overshoot = randint(0, 2)
        target_x = end_x + overshoot
        move_count = max(65, min(180, target_x + randint(-15, 20)))
        points = [[-start_x, -start_y, 0], [0, 0, 0]]
        weights = []
        for index in range(1, move_count):
            progress = index / (move_count - 1)
            weight = uniform(2.0, 8.0)
            if 0.54 < progress < 0.72:
                weight *= uniform(2.0, 5.0)
            if 0.82 < progress < 0.94:
                weight *= uniform(4.0, 10.0)
            weights.append(weight)
        final_hold = randint(280, 460)
        correction_times = [randint(35, 75) for _ in range(overshoot)]
        time_budget = max(1, passtime - final_hold - sum(correction_times))
        scale = time_budget / sum(weights)
        last_x = 0
        current_time = 0
        for index in range(1, move_count):
            progress = index / (move_count - 1)
            ease = progress * progress * (3 - 2 * progress)
            x = round(target_x * ease)
            y = round(end_y * ease + uniform(-1.0, 1.0) * (1 - progress))
            if x < last_x:
                x = last_x
            if index == move_count - 1:
                x = target_x
                y = end_y
            current_time += max(0, int(weights[index - 1] * scale))
            if index == move_count - 1:
                current_time = time_budget
            points.append([x, y, current_time])
            last_x = x

        for step_time in correction_times:
            target_x -= 1
            current_time += step_time
            points.append([target_x, end_y, current_time])
        points.append([end_x, end_y, passtime])

        aa_alphabet = "()*,-./0123456789:?@ABCDEFGHIJKLMNOPQRSTUVWXYZ_abcdefghijklmnopqr"
        alphabet_len = len(aa_alphabet)
        diffs = []
        pending = 0
        last_dx = last_dy = 0
        for index in range(len(points) - 1):
            dx = round(points[index + 1][0] - points[index][0])
            dy = round(points[index + 1][1] - points[index][1])
            dt = round(points[index + 1][2] - points[index][2])
            if dx == 0 and dy == 0 and dt == 0:
                continue
            if dx == 0 and dy == 0:
                pending += dt
                last_dx = dx
                last_dy = dy
            else:
                diffs.append((dx, dy, dt + pending))
                pending = 0
                last_dx = dx
                last_dy = dy
        if pending:
            diffs.append((last_dx, last_dy, pending))

        x_stream = []
        y_stream = []
        t_stream = []
        for dx, dy, dt in diffs:
            pair_char = None
            for pair_index, pair in enumerate(((1, 0), (2, 0), (1, -1), (1, 1), (0, 1), (0, -1), (3, 0), (2, -1), (2, 1))):
                if pair == (dx, dy):
                    pair_char = "stuvwxyz~"[pair_index]
                    break

            if pair_char:
                y_stream.append(pair_char)
            else:
                for value, stream in ((dx, x_stream), (dy, y_stream)):
                    magnitude = abs(value)
                    high = magnitude // alphabet_len
                    if high >= alphabet_len:
                        high = alphabet_len - 1
                    if value < 0:
                        stream.append("!")
                    if high:
                        stream.append("$")
                        stream.append(aa_alphabet[high])
                    stream.append(aa_alphabet[magnitude % alphabet_len])

            magnitude = abs(dt)
            high = magnitude // alphabet_len
            if high >= alphabet_len:
                high = alphabet_len - 1
            if dt < 0:
                t_stream.append("!")
            if high:
                t_stream.append("$")
                t_stream.append(aa_alphabet[high])
            t_stream.append(aa_alphabet[magnitude % alphabet_len])

        aa = "".join(x_stream) + "!!" + "".join(y_stream) + "!!" + "".join(t_stream)
        if c and s:
            base_len = len(aa)
            for index in range(0, len(s), 2):
                value = int(s[index:index + 2], 16)
                position = (c[0] * value * value + c[2] * value + c[4]) % base_len
                aa = aa[:position] + chr(value) + aa[position:]
        return aa
