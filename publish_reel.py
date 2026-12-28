import os
import json
import time
import urllib.request
import urllib.parse

GRAPH_API_VERSION = "v21.0"
BASE_GRAPH_URL = f"https://graph.facebook.com/{GRAPH_API_VERSION}"


def api_request(url, data=None, method="GET"):
    if data is not None:
        encoded = urllib.parse.urlencode(data).encode("utf-8")
        req = urllib.request.Request(url, data=encoded, method=method)
    else:
        req = urllib.request.Request(url, method=method)
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_caption_for_day(day_number, json_path="days-v2.json"):
    if not os.path.exists(json_path):
        return f"Day {day_number} of 30: QA & AI Automation 🚀 #QA #Testing #Automation #SoftwareTesting"
    with open(json_path, "r", encoding="utf-8") as f:
        days = json.load(f)
    for item in days:
        if item.get("day") == day_number:
            return item.get("caption", f"Day {day_number} of 30: QA & AI Automation 🚀")
    return f"Day {day_number} of 30: QA & AI Automation 🚀"


def publish_reel(day_number, video_url):
    ig_user_id = os.environ["IG_USER_ID"]
    access_token = os.environ["IG_ACCESS_TOKEN"]
    caption = get_caption_for_day(day_number)

    print(f"[Day {day_number}] Creating Reel container for: {video_url}")
    create_url = f"{BASE_GRAPH_URL}/{ig_user_id}/media"
    create_res = api_request(
        create_url,
        data={
            "media_type": "REELS",
            "video_url": video_url,
            "caption": caption,
            "share_to_feed": "true",
            "access_token": access_token,
        },
        method="POST",
    )
    creation_id = create_res["id"]
    print(f"[Day {day_number}] Container created: {creation_id}. Waiting for processing...")

    # Poll until Instagram finishes processing the video
    status_url = f"{BASE_GRAPH_URL}/{creation_id}?fields=status_code&access_token={access_token}"
    for attempt in range(30):
        status_res = api_request(status_url)
        status = status_res.get("status_code")
        print(f"  Attempt {attempt + 1}: status = {status}")
        if status == "FINISHED":
            break
        if status == "ERROR":
            raise RuntimeError(f"Instagram failed to process video: {status_res}")
        time.sleep(10)
    else:
        raise TimeoutError("Timed out waiting for Instagram to process the Reel.")

    # Publish the Reel
    publish_url = f"{BASE_GRAPH_URL}/{ig_user_id}/media_publish"
    publish_res = api_request(
        publish_url,
        data={
            "creation_id": creation_id,
            "access_token": access_token,
        },
        method="POST",
    )
    print(f"[Day {day_number}] Published successfully! Media ID: {publish_res.get('id')}")
    return publish_res