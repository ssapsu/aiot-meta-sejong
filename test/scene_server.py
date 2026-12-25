"""DT_SERVER 뷰어 서버 대신 SceneOutput JSONL을 원래 속도로 WebSocket에 보낸다. scene_bridge.py 시험용.

사용법: python test/scene_server.py <DT_SERVER>/examples/synthetic_region/synthetic_scene.jsonl
"""
import json
import sys
import time

from websockets.sync.server import serve

with open(sys.argv[1]) as f:
    lines = [line.strip() for line in f if line.strip()]


def replay(ws):
    first = json.loads(lines[0])["timestamp"]
    started = time.monotonic()
    for line in lines:
        time.sleep(max(0, started + json.loads(line)["timestamp"] - first - time.monotonic()))
        ws.send(line)
    print(f"{len(lines)}개 장면 전송 완료", flush=True)
    for _ in ws:  # 브리지가 끊을 때까지 연결 유지
        pass


with serve(replay, "127.0.0.1", 8005) as server:
    server.serve_forever()
