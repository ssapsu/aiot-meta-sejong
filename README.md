# Mobius_Docker Installation

**1. Clone this repository with the Mobius4 submodule**

    git clone --recurse-submodules https://github.com/ssapsu/aiot-meta-sejong.git
    cd aiot-meta-sejong

**2. Execute "install.sh"**

    sudo ./instatll.sh
    
**3. Execute "run.sh"**

    sudo ./run.sh
    
**4. Test using cURL**

    sudo ./test.sh
  
  
**You can follows below commands for each objective**
    
    Stop mobius docker containers 
    "sudo ./stop.sh"
    
    Remove mobius docker containers
    "sudo ./remove.sh"

    Check status of mobius docker containers
    "sudo ./status.sh"

    Show logs of mobius docker containers
    "sudo ./logs.sh"


# Snapshot of normal running Mobius docker 

In the snapshot, left console shows response of "Retrieve CES Resource" and right console describes request of "Retreive CSE Resoruce" respectively.

![정상동작 화면](https://user-images.githubusercontent.com/29790334/102583698-803f1280-4148-11eb-8fe4-878bda1df7a2.png)
![정상동작 화면](https://user-images.githubusercontent.com/29790334/102583766-9c42b400-4148-11eb-8d17-7aac7a91c216.png)


# Mobius4 구성

이 저장소는 [Mobius4](https://github.com/IoTKETI/mobius4)를 `mobius4/` 서브모듈(v4.25.2)로 두고 `docker compose`로 띄웁니다. clone할 때 `git clone --recurse-submodules`를 쓰거나, clone한 뒤 `git submodule update --init`을 실행하세요.

| 서비스 | 이미지 | 주소 |
|---|---|---|
| db | `postgis/postgis:17-3.5` | `localhost:5432` (loopback만) |
| mqtt | `eclipse-mosquitto:2` | `localhost:1883` |
| mobius4 | `./mobius4`에서 빌드 | `http://localhost:7579` |

세 서비스 모두 `network_mode: host`입니다. 그래서 구독의 알림 주소 `mqtt://localhost/...`가 호스트의 브로커를 가리킵니다.

예전 Mobius 2.x와 달라진 점:

- **AE-ID**: AE 생성 요청의 `X-M2M-Origin`이 그대로 AE-ID가 됩니다. 이후 그 AE 아래 요청은 같은 originator(`meta_sejong`)로 보내야 합니다.
- **API ID**: `N`(미등록) 또는 `R`(등록)로 시작해야 합니다.
- **MQTT 요청 토픽**: `/oneM2M/req/<originator>/Mobius4/json`
- **MQTT 알림 토픽**: `nu`가 `mqtt://localhost/<토픽>?ct=json`이면 `<토픽>/json`으로 발행됩니다. 예전처럼 `/oneM2M/req/Mobius2/<토픽>/json`이 아닙니다.
- **DB**: MySQL 대신 PostgreSQL + PostGIS를 씁니다. 예전 데이터는 옮겨지지 않습니다.
- **관리자 originator**: 첫 기동 때 생성되어 `docker compose logs mobius4`에 한 번만 출력되고, `identity` 볼륨에 저장됩니다.


## Authors

* **JongGwan An** - *Initial work* - [Cftn] (https://github.com/Cftn) (jg.an@keti.re.kr, jg.an.1182@gmail.com)


