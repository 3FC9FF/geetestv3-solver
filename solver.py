import time, json, requests
from random import randint, choice
from hashlib import md5
from curl_cffi import Session
from lib.encryptor import Encryptor
from lib.utils import Geetest
from lib.slider import SlideSolver
from lib.logging import printf, Levels, C, Fore


class GeetestV3:
    def __init__(self, site_url: str, gt: str, challenge: str, gpu: str, proxy: str = None):
        self.gt = gt
        self.challenge = challenge
        self.site_url = site_url
        self.gpu = gpu
        self.session = Session(impersonate="chrome146")
        if proxy is not None:
            self.session.proxies.update({
                "https": proxy,
                "http": proxy
            })
        self.session.headers = {
            'accept': '*/*',
            'accept-language': 'en-US,en;q=0.9',
            'cache-control': 'no-cache',
            'pragma': 'no-cache',
            'priority': 'u=1, i',
            'referer': site_url,
            'sec-ch-ua': '"Chromium";v="148", "Google Chrome";v="148", "Not/A)Brand";v="99"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'script',
            'sec-fetch-mode': 'no-cors',
            'sec-fetch-site': 'cross-site',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36',
        }
        self.encryptor = Encryptor()

    def solve(self):
        self.session.get(
            "https://api.geetest.com/gettype.php",
            params={
                "gt": self.gt,
                "callback": Geetest.callback()
            }
        )
        fp_i = "-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1!!-1"
        self.cb = Geetest.callback()
        task_response = self.session.get(
            "https://api.geetest.com/get.php",
            params={
                "gt": self.gt,
                "challenge": self.challenge,
                "lang": "en",
                "pt": 0,
                "client_type": "web",
                "callback": self.cb,
                "w": self.encryptor.encrypt({
                    "gt": self.gt,
                    "challenge": self.challenge,
                    "offline": False,
                    "new_captcha": True,
                    "product": "embed",
                    "lang": "en",
                    "protocol": "https://",
                    "type": "fullpage",
                    "static_servers": [
                        "static.geetest.com/",
                        "static.geevisit.com/"
                    ],
                    "click": "/static/js/click.3.1.2.js",
                    "beeline": "/static/js/beeline.1.0.1.js",
                    "voice": "/static/js/voice.1.2.6.js",
                    "fullpage": "/static/js/fullpage.9.2.0-guwyxh.js",
                    "slide": "/static/js/slide.7.9.3.js",
                    "geetest": "/static/js/geetest.6.0.9.js",
                    "aspect_radio": {
                        "slide": 103,
                        "click": 128,
                        "voice": 128,
                        "beeline": 50
                    },
                    "cc": 14,
                    "ww": True,
                    "i": fp_i
                })
            }
        )
        self.task = Geetest.parse_response(self.cb, task_response.text)
        # print(self.task)
        printf(
            Levels.INFO,
            args={
                "c": self.task["data"]["c"],
                "s": self.task["data"]["s"]
            }
        )
        self.cb = Geetest.callback()
        self.passtime = randint(1300, 2600)
        unix_ts = int(time.time() * 1000)
        w = self.encryptor.encrypt({
            "lang": "en",
            "type": "fullpage",
            "tt": self.encryptor.encode_tt(self.passtime, self.task["data"]["c"], self.task["data"]["s"]),
            "light": "DIV_0",
            "s": md5(Geetest.custom_b64("M(*((1((M((").encode()).hexdigest(),
            "h": md5(Geetest.custom_b64(fp_i.replace("!!", "magic data")).encode()).hexdigest(),
            "hh": md5(fp_i.replace("!!", "magic data").encode()).hexdigest(),
            "hi": md5(fp_i.encode()).hexdigest(),
            "vip_order": -1,
            "ct": -1,
            "ep": {
                "v": "9.2.0-guwyxh",
                "te": False,
                "$_BBn": True,
                "ven": self.gpu.split("~")[0],
                "ren": self.gpu.split("~")[1],
                "fp": [
                    "move",
                    randint(100, 500),
                    randint(500, 1000),
                    unix_ts + randint(1000, 2000),
                    "pointermove"
                ],
                "lp": [
                    "up",
                    randint(100, 500),
                    randint(100, 500),
                    unix_ts + randint(1000, 2000),
                    "pointerup"
                ],
                "em": {
                    "ph": 0,
                    "cp": 0,
                    "ek": "11",
                    "wd": 1,
                    "nt": 0,
                    "si": 0,
                    "sc": 0
                },
                "tm": {
                    "a": unix_ts + randint(1000, 2000),
                    "b": 0,
                    "c": 0,
                    "d": 0,
                    "e": 0,
                    "f": unix_ts + randint(1000, 2000),
                    "g": unix_ts + randint(1000, 2000),
                    "h": unix_ts + randint(1000, 2000),
                    "i": unix_ts + randint(1000, 2000),
                    "j": unix_ts + randint(1000, 2000),
                    "k": 0,
                    "l": unix_ts + randint(1000, 2000),
                    "m": unix_ts + randint(1000, 2000),
                    "n": unix_ts + randint(1000, 2000),
                    "o": unix_ts + randint(1000, 2000),
                    "p": unix_ts + randint(1000, 2000),
                    "q": unix_ts + randint(1000, 2000),
                    "r": unix_ts + randint(1000, 2000),
                    "s": unix_ts + randint(1000, 2000),
                    "t": unix_ts + randint(1000, 2000),
                    "u": unix_ts + randint(1000, 2000)
                },
                "dnf": "dnf",
                "by": 0
            },
            "passtime": self.passtime,
            "rp": md5(f"{self.gt}{self.challenge}{self.passtime}".encode()).hexdigest(),
            "captcha_token": "1524082591", # static value ahhh,ok
            "tsfq": "xovrayel" # static value ahhh,ok
        }, False)

        type_response = self.session.get(
            "https://api.geevisit.com/ajax.php",
            params={
                "gt": self.gt,
                "challenge": self.challenge,
                "lang": "en",
                "pt": 0,
                "client_type": "web",
                "callback": self.cb,
                "w": w
            }
        )
        #print(type_response.text)
        self.type = Geetest.parse_response(self.cb, type_response.text)["data"]["result"]
        if self.type != "slide":
            return {
                "solved": False,
                "error": "UNSUPPORTED_TYPE"
            }
        self.cb = Geetest.callback()
        challenge_response = self.session.get(
            "https://api.geevisit.com/get.php",
            params={
                'is_next': 'true',
                'type': 'slide3',
                'gt': self.gt,
                'challenge': self.challenge,
                'lang': 'en',
                'https': 'false',
                'protocol': 'https://',
                'offline': 'false',
                'product': 'embed',
                'api_server': 'api.geevisit.com',
                'isPC': 'true',
                'autoReset': 'true',
                'width': '100%',
                'callback': self.cb
            }
        )
        self.gettask = Geetest.parse_response(self.cb, challenge_response.text)
        # print(self.gettask)
        printf(
            Levels.CHALLENGE,
            args={
                "challenge": self.gettask["challenge"],
                "type": self.type
            }
        )
        self.cb = Geetest.callback()
        imgload_start = time.time()
        slider = SlideSolver(
            self.session.get(f"https://static.geetest.com/{self.gettask["slice"]}").content,
            self.session.get(f"https://static.geetest.com/{self.gettask["bg"]}",).content,
            self.session.get(f"https://static.geetest.com/{self.gettask["fullbg"]}").content,
            self.gettask["ypos"],
        )
        distance = slider.find_puzzle_piece_position()
        slide_passtime = randint(1400, 1900)
        userresponse = Geetest.userresponse(distance, self.gettask["challenge"])
        printf(
            Levels.INFO,
            args={
                "distance": distance,
                "userresponse": userresponse
            }
        )

        w = self.encryptor.encrypt({
            "lang": "en",
            "userresponse": userresponse,
            "passtime": slide_passtime,
            "imgload": max(1, int((time.time() - imgload_start) * 1000)),
            "aa": self.encryptor.encode_aa(distance, self.gettask["c"], self.gettask["s"], slide_passtime),
            "ep": {
                "v": "7.9.3",
                "$_BIT": False,
                "me": True,
                "tm": {
                    "a": unix_ts + randint(1000, 2000),
                    "b": unix_ts + randint(1000, 2000),
                    "c": unix_ts + randint(1000, 2000),
                    "d": 0,
                    "e": 0,
                    "f": unix_ts + randint(1000, 2000),
                    "g": unix_ts + randint(1000, 2000),
                    "h": unix_ts + randint(1000, 2000),
                    "i": unix_ts + randint(1000, 2000),
                    "j": unix_ts + randint(1000, 2000),
                    "k": unix_ts + randint(1000, 2000),
                    "l": unix_ts + randint(1000, 2000),
                    "m": unix_ts + randint(1000, 2000),
                    "n": unix_ts + randint(1000, 2000),
                    "o": unix_ts + randint(1000, 2000),
                    "p": unix_ts + randint(1000, 2000),
                    "q": unix_ts + randint(1000, 2000),
                    "r": unix_ts + randint(1000, 2000),
                    "s": unix_ts + randint(1000, 2000),
                    "t": unix_ts + randint(1000, 2000),
                    "u": unix_ts + randint(1000, 2000)
                },
                "td": -1
            },
            "h9s9": "1816378497", # static value ahhh,ok
            "rp": md5(f"{self.gettask["gt"]}{self.gettask["challenge"][:32]}{slide_passtime}".encode()).hexdigest()
        })

        checkcaptcha_response = self.session.get(
            "https://api.geevisit.com/ajax.php",
            params={
                "gt": self.gettask["gt"],
                "challenge": self.gettask["challenge"],
                "lang": "en",
                "$_BCm": 0,
                "client_type": "web",
                "callback": self.cb,
                "w": w
            }
        )
        parsed = Geetest.parse_response(self.cb, checkcaptcha_response.text)
        #print(parsed)
        if parsed["success"] == 1:
            printf(
                Levels.SOLVED,
                args={
                    "validate": parsed["validate"],
                    "gt": self.gettask["gt"],
                    "challenge": self.gettask["challenge"]
                }
            )
            return {
                "solved": True,
                "validate": parsed["validate"],
                "score": parsed["score"],
                "challenge": self.gettask["challenge"]
            }
        else:
            printf(
                Levels.FAILED,
                args={
                    "message": parsed["message"]
                }
            )
            return {
                "solved": False,
            }


if __name__ == "__main__":
    init_params = requests.get(
        f"https://2captcha.com/api/v1/captcha-demo/gee-test/init-params?t={int(time.time() * 1000)}"
    ).json()
    result = GeetestV3(
        "https://2captcha.com/demo/geetest",
        init_params["gt"],
        init_params["challenge"],
        choice(open("./assets/gpus.txt", "r").readlines()).strip(),
    ).solve()
    if result["solved"] == True:
        r = requests.post(
            "https://2captcha.com/api/v1/captcha-demo/gee-test/verify",
            json={
                "geetest_challenge": result["challenge"],
                "geetest_validate": result["validate"],
                "geetest_seccode": f"{result["validate"]}|jordan"
            }
        ).json()
        print(r)
