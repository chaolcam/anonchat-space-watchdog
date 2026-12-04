import json
import os
import sys
import urllib.error
import urllib.request

SPACE = "emre232142/anonchat"
API = "https://huggingface.co/api/spaces/" + SPACE


def request(url, method="GET", token=None):
    headers = {"User-Agent": "anonchat-space-monitor/1.0", "Accept": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, method=method, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read()


def main():
    try:
        info = json.loads(request(API))
        stage = info.get("runtime", {}).get("stage")
        print("Space durumu:", stage)
        if stage != "SLEEPING":
            if stage in ("RUNNING", "BUILDING", "BUILDING_QUEUED", "RUNNING_BUILDING", "RUNNING_APP_STARTING", "APP_STARTING", "STARTING"):
                return 0
            print("Space uyku dışında bir durumda; otomatik yeniden başlatma yapılmadı.")
            return 1
        token = os.environ.get("HF_WAKE_TOKEN")
        if not token:
            print("HF_WAKE_TOKEN sırrı eksik.")
            return 1
        request(API + "/restart", method="POST", token=token)
        print("Uyuyan Space için uyandırma isteği gönderildi.")
        return 0
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError, KeyError) as exc:
        print("Durum kontrolü veya uyandırma başarısız:", type(exc).__name__)
        return 1


if __name__ == "__main__":
    sys.exit(main())
