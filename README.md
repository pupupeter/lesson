# 어떤 탈것을 타 볼까요? 🚗

네 가지 탈것 중 하나를 골라 여행 장면을 미리 보는 **한 페이지 웹사이트**입니다.
좌우 버튼(또는 키보드 ←/→, 스와이프)으로 탈것을 바꾸고, 장면 위의 이름표를 누르면 길가의 생물·물건 안내가 장면 위에 나타납니다.

| # | 탈것 | 장면 | 길가 안내 |
|---|------|------|-----------|
| 1 | 소달구지 | 시골길과 논밭 풍경 | 백로 · 참새 · 벼 · 허수아비 |
| 2 | 오토바이 | 꽉 막힌 도심 도로 | 신호등 · 택시 · 시내버스 · 비둘기 |
| 3 | 사파리 오프로드 차량 | 아프리카 대초원 | 기린 · 코끼리 · 얼룩말 · 사자 |
| 4 | 테슬라 | 밤의 대도시 고층 빌딩 | 초고층 빌딩 · 대형 전광판 · 전기차 충전소 · 가로등 |

## 화면 구성
- 뒤쪽 위에서 바라보는 시점(체이스 캠): 가까운 곳에서 먼 곳으로 이어지는 도로, 양옆에 풍경
- 각 장소마다 움직이는 안내 대상 4개와 이름표 — 이름표에 마우스를 올리면 차가 멈추고, 누르면 설명이 장면 위에 표시
- 「이 차로 선택하기」 버튼
- 스크롤 없이 한 화면에 모든 정보 표시

## 기술
- 순수 HTML/CSS/JavaScript (Canvas 2D 의사 3D 도로 렌더링), 빌드 없이 바로 실행
- 모든 그림은 [Agent Sprite Forge](https://github.com/0x0funky/agent-sprite-forge)의 **codeart2d**로 코드로 그린 픽셀 아트입니다 (이미지 생성 모델 미사용)
  - `art/gen_art.py` → 휴대용 SVG 스프라이트 → `svg_render.py --crisp --strict-qc`로 PNG 렌더링
  - `art/parallax/*.json` → `parallax_build.py`로 하늘·구름·산 능선 배경 레이어와 parallax plan 생성 (QA 통과)

## 실행
`index.html`을 브라우저로 열거나 GitHub Pages로 배포하세요.
`?car=1`~`4`를 붙이면 해당 탈것 화면으로 바로 열립니다 (예: `https://pupupeter.github.io/lesson/?car=3`).

그림을 다시 만들려면:
```bash
pip install numpy pillow "resvg-py>=0.5,<0.6"
ASF=/path/to/agent-sprite-forge ./build.sh
```

## 장면 분해 (素材拆解)
`breakdown/` 폴더에 네 장면을 GIF와 음악으로 나눠 두었습니다 — 갤러리: `breakdown/index.html`

| 파일 | 내용 |
|------|------|
| `background.gif` | 탈것·안내 대상 없이 반복되는 장면 배경 |
| `vehicle.gif` | 탈것 (투명 배경, 흔들림 애니메이션) |
| `guide1~4_<이름>.gif` | 안내 대상 4개 (이름표 포함, 투명 배경) |
| `bgm.mp3` | 장면별 배경 음악 (끊김 없이 반복, 코드로 합성) |

다시 만들려면: `python art/breakdown.py Jua-Regular.ttf` (pillow, numpy, ffmpeg 필요)

## Web:Bit 리모컨 (Webduino Blockly)
오른쪽 위에서 운전 모드를 고릅니다 (`?mode=auto` / `?mode=webbit`로도 지정 가능).
- **자동**: 차가 계속 앞으로 달립니다.
- **Web:Bit**: 차가 멈춘 상태로 기다리다가 Web:Bit에서 MQTT 메시지를 받으면 출발합니다.
- 서버: `wss://mqtt1.webduino.io:443/mqtt` (Webduino 기본 서버) · 토픽: `pupupeter-lesson-car` (`?topic=이름`으로 변경 가능)
- 명령: `auto` / `webbit`(모드 전환) · `toggle`(출발/정지) · `go` · `stop` · `next` · `prev` · `select` · `1`~`4`
- 키보드 테스트: 스페이스 키 = 출발/정지

## Web:Bit 積木參考 (`webbit/`)
- `webbit/index.html` — 按鈕遙控、九軸體感遙控、JSON 讀取選車（show / control）的積木參考圖
- `webbit/cars.json` — 四台車的背景、車子、音樂圖片網址，以及最新選車 JSON 網址、MQTT 主題
