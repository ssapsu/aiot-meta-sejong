#!/usr/bin/env python
"""DT_SERVER의 사람 장면(SceneOutput, Zenoh)을 받아 Mobius4 컨테이너에 CIN으로 저장한다."""
import configparser
import json
import threading
import time
import uuid

import requests
import zenoh

config = configparser.ConfigParser()
config.read("config.ini")

HTTP_URL = "http://{}:{}".format(
    config.get("IOT", "IOTPLATFORM_IP"), config.get("IOT", "IOTPLATFORM_HTTP_PORT")
)
AE_NAME = config.get("oneM2M", "AE_NAME")
ZENOH_ENDPOINT = config.get("SCENE", "ZENOH_ENDPOINT")
SCENE_TOPIC = config.get("SCENE", "SCENE_TOPIC")
CONTAINER = config.get("SCENE", "CONTAINER")
MIN_INTERVAL = 1 / config.getfloat("SCENE", "MAX_HZ")

latest = None
arrived = threading.Event()


def on_sample(sample):
    # 저장이 밀려도 실시간을 따라가도록 가장 최근 장면만 남긴다.
    global latest
    latest = sample.payload.to_bytes()
    arrived.set()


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


def main():
    zenoh_config = zenoh.Config()
    zenoh_config.insert_json5("mode", '"client"')
    zenoh_config.insert_json5("connect/endpoints", json.dumps([ZENOH_ENDPOINT]))

    with zenoh.open(zenoh_config) as session, requests.Session() as http:
        subscriber = session.declare_subscriber(SCENE_TOPIC, on_sample)
        print(f"구독 시작: {ZENOH_ENDPOINT} {SCENE_TOPIC} -> {AE_NAME}/{CONTAINER}", flush=True)
        while True:
            arrived.wait()
            arrived.clear()
            started = time.monotonic()
            try:
                scene = json.loads(latest)
                # SceneOutput이 아닌 데이터는 저장 전에 여기서 걸러진다.
                summary = f"timestamp={scene['timestamp']} people={len(scene['people'])}"
                post_scene(http, scene)
                print("저장:", summary, flush=True)
            except (ValueError, KeyError, TypeError, RuntimeError, requests.RequestException) as e:
                print("저장 실패:", e, flush=True)
            time.sleep(max(0, MIN_INTERVAL - (time.monotonic() - started)))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
