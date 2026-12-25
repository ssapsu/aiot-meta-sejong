#!/usr/bin/env python
"""DT_SERVER의 사람 장면(SceneOutput)을 WebSocket으로 받아 Mobius4 컨테이너에 CIN으로 저장한다."""
import configparser
import json
import time
import uuid

import requests
from websockets.exceptions import WebSocketException
from websockets.sync.client import connect

config = configparser.ConfigParser()
config.read("config.ini")

HTTP_URL = "http://{}:{}".format(
    config.get("IOT", "IOTPLATFORM_IP"), config.get("IOT", "IOTPLATFORM_HTTP_PORT")
)
AE_NAME = config.get("oneM2M", "AE_NAME")
SCENE_WS_URL = config.get("SCENE", "SCENE_WS_URL")
CONTAINER = config.get("SCENE", "CONTAINER")
MIN_INTERVAL = 1 / config.getfloat("SCENE", "MAX_HZ")


def post_scene(http, scene):
    response = http.post(
        f"{HTTP_URL}/Mobius/{AE_NAME}/{CONTAINER}",
        headers={
            "Content-Type": "application/json;ty=4",
            "Accept": "application/json",
            "X-M2M-Origin": AE_NAME,
            "X-M2M-RI": uuid.uuid4().hex,
        },
        data=json.dumps({"m2m:cin": {"con": scene}}),
        timeout=5,
    )
    if response.status_code != 201:
        raise RuntimeError(f"{response.status_code} {response.text}")


def relay(ws, http):
    next_post = 0
    for message in ws:
        now = time.monotonic()
        if now < next_post:
            continue
        try:
            scene = json.loads(message)
            # 장면이 없을 때 1초마다 오는 상태 메시지
            if scene.get("type") == "status":
                continue
            # SceneOutput이 아닌 데이터는 저장 전에 여기서 걸러진다.
            summary = f"timestamp={scene['timestamp']} people={len(scene['people'])}"
            next_post = max(next_post + MIN_INTERVAL, now)
            post_scene(http, scene)
            print("저장:", summary, flush=True)
        except (ValueError, KeyError, TypeError, AttributeError, RuntimeError, requests.RequestException) as e:
            print("저장 실패:", e, flush=True)


def main():
    with requests.Session() as http:
        while True:
            try:
                with connect(SCENE_WS_URL) as ws:
                    print(f"연결됨: {SCENE_WS_URL} -> {AE_NAME}/{CONTAINER}", flush=True)
                    relay(ws, http)
                print("연결이 끊겨 다시 연결합니다.", flush=True)
            except (OSError, WebSocketException) as e:
                print("장면 서버에 연결할 수 없어 다시 시도합니다:", e, flush=True)
            time.sleep(3)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
