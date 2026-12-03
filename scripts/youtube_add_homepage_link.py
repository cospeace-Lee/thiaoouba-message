"""유튜브 @cosviva 모든 영상 설명란 첫 줄에 홈피 안내 문구를 넣는 스크립트.

- 기존 설명, 제목, 태그, 카테고리는 그대로 두고 맨 위에 안내 한 줄만 붙입니다.
- 이미 홈피 주소가 들어 있는 영상은 건너뜁니다. 그래서 몇 번을 다시 돌려도 안전합니다.
- 조회수가 높은 영상부터 처리합니다.
- 유튜브 API 하루 한도(10,000)로 하루에 약 190편까지만 고칠 수 있습니다.
  한도에 걸리면 멈추고, 다음 날 다시 실행하면 남은 영상부터 이어서 고칩니다.

사용법 (이 폴더에 client_secret.json 이 있어야 합니다):
  python scripts/youtube_add_homepage_link.py            # 미리보기만 (아무것도 안 바꿈)
  python scripts/youtube_add_homepage_link.py --apply    # 실제로 고치기
  python scripts/youtube_add_homepage_link.py --apply --limit 5   # 5편만 먼저 시험
"""

import argparse
import csv
import sys
from datetime import datetime
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

HERE = Path(__file__).resolve().parent
CLIENT_SECRET = HERE / "client_secret.json"
TOKEN = HERE / ".yt_token.json"
PREVIEW_CSV = HERE / "youtube_preview.csv"
LOG_CSV = HERE / "youtube_update_log.csv"
SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]

HOME = "https://thiaoouba-message.pages.dev/"
MARKER = "thiaoouba-message.pages.dev"
DEFAULT_LINE = f"🌿 마음의 주권을 회복하는 홈피 (불안·공허·관계, 고민별로 영상을 모아 두었습니다) → {HOME}"

# 홈피 '고민별 영상'에 들어간 영상은 그 고민 칸으로 바로 가는 주소를 넣습니다.
WORRIES = {
    "worry-anxiety": ("불안할 때", ["sFve6k5CNh8", "1D3qA7mpf9s", "MOta5n2b7yw", "KaYQMc9M2as"]),
    "worry-empty": ("삶이 공허할 때", ["wGIeiK01ZOM", "J173dLYxSvk", "izPhDMW7pF0", "NrRKBvUbIkM"]),
    "worry-relationship": ("관계가 힘들 때", ["jUKDzQN7kF0", "UIBIE0660IY", "sfUhS9ljPkQ", "4KhAbMTSeXo"]),
    "worry-swayed": ("남에게 휘둘릴 때", ["qWkqPWGNi5c", "2scDSQ0auck", "RDP33tnttXQ", "nxzltQWAB1w"]),
    "worry-suffering": ("고통의 이유가 궁금할 때", ["aZQHdy82ENE", "7HGkrn7lvQY", "BWJYG3FdTws", "omtJME52m94"]),
    "worry-rest": ("지친 마음을 쉬고 싶을 때", ["iV2QA8e3xU4", "UyTcxYmCEVE", "Er1kyk8OK2Y"]),
}
VIDEO_WORRY = {}
for anchor, (label, ids) in WORRIES.items():
    for vid in ids:
        VIDEO_WORRY.setdefault(vid, (anchor, label))


def header_for(video_id):
    if video_id in VIDEO_WORRY:
        anchor, label = VIDEO_WORRY[video_id]
        return f"🌿 마음의 주권을 회복하는 홈피 · '{label}' 영상 모음 → {HOME}#{anchor}"
    return DEFAULT_LINE


def get_service():
    creds = None
    if TOKEN.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CLIENT_SECRET.exists():
                sys.exit(f"client_secret.json 이 없습니다: {CLIENT_SECRET}")
            flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET), SCOPES)
            creds = flow.run_local_server(port=0, prompt="consent")
        TOKEN.write_text(creds.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=creds)


def all_videos(yt):
    ch = yt.channels().list(part="contentDetails,snippet", mine=True).execute()
    if not ch.get("items"):
        sys.exit("로그인한 계정에 채널이 없습니다. @cosviva 채널 계정으로 로그인했는지 확인해 주세요.")
    print("채널:", ch["items"][0]["snippet"]["title"])
    uploads = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]

    ids, token = [], None
    while True:
        r = yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=50, pageToken=token).execute()
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        token = r.get("nextPageToken")
        if not token:
            break

    videos = []
    for i in range(0, len(ids), 50):
        r = yt.videos().list(part="snippet,statistics", id=",".join(ids[i:i + 50])).execute()
        videos += r["items"]
    videos.sort(key=lambda v: int(v.get("statistics", {}).get("viewCount", 0)), reverse=True)
    return videos


def main():
    # 예약 작업 등으로 실행될 때 제목 속 이모지 때문에 멈추지 않도록
    for stream in (sys.stdout, sys.stderr):
        if stream and hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="실제로 설명란을 고칩니다")
    ap.add_argument("--limit", type=int, default=0, help="이번에 고칠 최대 편수")
    args = ap.parse_args()

    yt = get_service()
    videos = all_videos(yt)
    todo = [v for v in videos if MARKER not in v["snippet"].get("description", "")]
    print(f"전체 {len(videos)}편 · 이미 홈피 주소 있음 {len(videos) - len(todo)}편 · 고칠 영상 {len(todo)}편")
    if args.limit:
        todo = todo[: args.limit]

    if not args.apply:
        with PREVIEW_CSV.open("w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["조회수", "영상ID", "제목", "새 첫 줄"])
            for v in todo:
                w.writerow([v.get("statistics", {}).get("viewCount", 0), v["id"], v["snippet"]["title"], header_for(v["id"])])
        print(f"미리보기만 했습니다. 목록: {PREVIEW_CSV}")
        print("실제로 고치려면 --apply 를 붙여 다시 실행하세요.")
        return

    done = 0
    new_log = not LOG_CSV.exists()
    with LOG_CSV.open("a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        if new_log:
            w.writerow(["시각", "영상ID", "제목", "결과"])
        for v in todo:
            sn = v["snippet"]
            desc = sn.get("description", "")
            new_desc = header_for(v["id"]) + "\n\n" + desc if desc.strip() else header_for(v["id"])
            if len(new_desc) > 5000:
                w.writerow([datetime.now().isoformat(timespec="seconds"), v["id"], sn["title"], "건너뜀: 설명이 5000자를 넘음"])
                continue
            body_snippet = {"title": sn["title"], "description": new_desc, "categoryId": sn["categoryId"]}
            for key in ("tags", "defaultLanguage", "defaultAudioLanguage"):
                if key in sn:
                    body_snippet[key] = sn[key]
            try:
                yt.videos().update(part="snippet", body={"id": v["id"], "snippet": body_snippet}).execute()
            except HttpError as e:
                reason = e.error_details[0].get("reason") if getattr(e, "error_details", None) else str(e)
                w.writerow([datetime.now().isoformat(timespec="seconds"), v["id"], sn["title"], f"실패: {reason}"])
                if "quota" in str(reason).lower():
                    print(f"오늘 API 한도에 도달했습니다. {done}편 고쳤습니다. 내일 같은 명령을 다시 실행하세요.")
                    return
                continue
            done += 1
            w.writerow([datetime.now().isoformat(timespec="seconds"), v["id"], sn["title"], "완료"])
            print(f"[{done}] {sn['title'][:50]}")
    print(f"끝났습니다. 이번에 {done}편 고쳤습니다. 기록: {LOG_CSV}")


if __name__ == "__main__":
    main()
