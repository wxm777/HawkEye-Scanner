import requests
from core.jwt_engine import audit_jwt


def run_pipeline(target_info):
    """单目标网络抓取与流转管道"""
    url = target_info.get("url")
    user = target_info.get("user")
    pwd = target_info.get("pwd")

    try:
        # 1. 模拟登录，尝试抓取 Token
        resp = requests.post(url, json={"username": user, "password": pwd}, timeout=5)

        if resp.status_code == 200:
            resp_json = resp.json()
            # 链式容错提取，兼容不同的大厂 API 格式
            token = resp_json.get("token") or resp_json.get("data", {}).get("token")

            if token:
                # 2. 拿到 Token 后，移交给核心引擎进行静默破解
                audit_jwt(token, url)

    except Exception:
        # 生产级高并发模式：彻底静默所有网络异常，防止日志污染
        return None