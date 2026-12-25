"""SceneOutput JSONL 기록을 원래 속도로 Zenoh에 발행한다. scene_bridge.py 시험용.

사용법: python test/scene_pub.py <DT_SERVER>/examples/synthetic_region/synthetic_scene.jsonl
"""
import json
import sys
import time

import zenoh

ENDPOINT = "tcp/127.0.0.1:7447"
TOPIC = "meta-sejong/scene/v1"

with open(sys.argv[1]) as f:
    lines = [line.strip() for line in f if line.strip()]

config = zenoh.Config()
config.insert_json5("mode", '"client"')
config.insert_json5("connect/endpoints", json.dumps([ENDPOINT]))

with zenoh.open(config) as session:
    publisher = session.declare_publisher(TOPIC)
    time.sleep(1)  # 구독자와 연결될 시간
    first = json.loads(lines[0])["timestamp"]
    started = time.monotonic()
    for line in lines:
        time.sleep(max(0, started + json.loads(line)["timestamp"] - first - time.monotonic()))
        publisher.put(line)
    print(f"{len(lines)}개 장면 발행 완료")
