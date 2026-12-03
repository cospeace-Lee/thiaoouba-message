# 유튜브 ↔ 홈피 연결 체크리스트

## 1. 영상 설명란 첫 줄 (스크립트로 자동)

`scripts/youtube_add_homepage_link.py`가 모든 영상 설명란 맨 위에 아래 한 줄을 넣습니다. 기존 설명·제목·태그는 바뀌지 않습니다.

- 홈피 '고민별 영상'에 들어간 영상: `🌿 마음의 주권을 회복하는 홈피 · '불안할 때' 영상 모음 → https://thiaoouba-message.pages.dev/#worry-anxiety`
- 나머지 영상: `🌿 마음의 주권을 회복하는 홈피 (불안·공허·관계, 고민별로 영상을 모아 두었습니다) → https://thiaoouba-message.pages.dev/`

하루 API 한도 때문에 하루 약 190편씩, 이틀에 걸쳐 끝납니다.

### 처음 한 번만: Google API 열쇠 만들기 (약 10분)

1. https://console.cloud.google.com 에 @cosviva 채널 계정으로 로그인 → 위쪽 프로젝트 선택 → **새 프로젝트** (이름: cosviva-youtube)
2. 왼쪽 메뉴 **API 및 서비스 → 라이브러리** → "YouTube Data API v3" 검색 → **사용**
3. **API 및 서비스 → OAuth 동의 화면** → 외부 → 앱 이름·이메일만 넣고 저장 → **대상(테스트 사용자)** 에 채널 계정 이메일 추가
4. **API 및 서비스 → 사용자 인증 정보 → 사용자 인증 정보 만들기 → OAuth 클라이언트 ID** → 애플리케이션 유형 **데스크톱 앱** → 만들기 → **JSON 다운로드**
5. 받은 파일 이름을 `client_secret.json`으로 바꿔 `scripts` 폴더에 넣기 (이 파일은 git에 올라가지 않습니다)

### 실행

```powershell
python scripts/youtube_add_homepage_link.py
```
처음 실행하면 브라우저가 열리고 Google 로그인·허용 화면이 나옵니다. "확인되지 않은 앱" 경고가 나오면 **고급 → 이동**을 누르세요(직접 만든 앱이라 나오는 경고입니다). 이 명령은 미리보기만 만들고(`scripts/youtube_preview.csv`) 아무것도 바꾸지 않습니다.

```powershell
python scripts/youtube_add_homepage_link.py --apply --limit 3
```
3편만 먼저 고쳐 보고 유튜브에서 확인한 뒤, 이상 없으면 `--limit` 없이 실행합니다. 한도에 걸리면 다음 날 같은 명령을 다시 실행하면 됩니다.

## 2. 손으로 해야 하는 것 (API로는 안 되는 일)

| 할 일 | 상태 / 문구 |
|---|---|
| 채널 정보·배너 링크 | 이미 채널 헤더에 `thiaoouba-message.pages.dev` 링크가 있음. 링크 제목을 "마음의 주권을 회복하는 홈피"로 바꾸면 좋음 (YouTube 스튜디오 → 맞춤설정 → 기본 정보 → 링크) |
| 고정 댓글 (조회수 상위 10편) | 아래 문구로 댓글 → ⋮ → **고정** |
| 영상 마지막 10초 멘트 | 새 영상부터 녹음 |
| 커뮤니티 탭 | 주 1회, 아래 예시처럼 |

### 고정 댓글 문구
```
이 영상이 마음에 닿으셨다면, 비슷한 고민별로 영상을 모아 둔 홈피도 둘러보세요.
불안할 때 · 삶이 공허할 때 · 관계가 힘들 때 · 남에게 휘둘릴 때
👉 https://thiaoouba-message.pages.dev/
```

조회수 상위 10편 (2026-12-03 기준): LK-99 피어나라(6FmnAtzZGNk), 전생을 잊어야만 했던 이유(7HGkrn7lvQY), 티아우바 행성 문명 브리핑(VKUCOHFAN4Q), 제프티(Ir7OVjLC9qs), LK-99 Bloom(REYKE5Nv9oM), 일론 LK-99(dJ4QXmDYoVA), Chapter06 소리·색채·진동(Er1kyk8OK2Y), LK-99 제6특허(j4otGRLmR_o), 9개의 몸 구조(PoMRgus0Jek), Chapter10 미래사회(CWyKA0hEVDY)

### 영상 끝 멘트
> "이 주제를 더 깊이 보고 싶으시면, 설명란의 홈피에 고민별로 모아 두었습니다."

### 커뮤니티 글 예시
> 머리로는 아는데 마음이 따라 주지 않는 날이 있습니다. 그런 날을 위한 영상들을 '불안할 때' 칸에 모아 두었습니다.
> 👉 https://thiaoouba-message.pages.dev/#worry-anxiety

## 3. 홈피에 새로 생긴 것 (2026-12-03)

- 첫 화면 한 문장: "불안하고 공허한 마음, 남에게 휘둘리지 않고 내가 주인이 되는 법을 함께 찾습니다."
- **처음 오셨다면, 이 다섯 편부터** (`#start`)
- **고민별 영상 6칸** (`#worry-anxiety`, `#worry-empty`, `#worry-relationship`, `#worry-swayed`, `#worry-suffering`, `#worry-rest`)
- **7일 마음 주권 회복 실천** (`#seven-days`)
- **이 홈피 전하기**: 공유·링크 복사·QR코드(`images/qr.png`, 카드 인쇄용)
- '티아우바' 소개와 8가지 주제는 아래쪽 '깊이 보기'로 옮김
- 앞서 추가된 '오늘의 한 문장'은 그대로 두고, 핵심 7편 순서(봤어요 체크)는 '더 깊이: 핵심 메시지 7부작'(`#series`)으로 옮김. 고민 칩(마음 길잡이, 고민당 영상 1편)은 고민별 영상 6칸과 겹쳐 뺌
