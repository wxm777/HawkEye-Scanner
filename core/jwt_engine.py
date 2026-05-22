import base64
import json
import hmac
import hashlib


def decode_base64url(data):
    """处理 Base64Url 畸变并解码"""
    missing_padding = len(data) % 4
    if missing_padding != 0:
        data += '=' * (4 - missing_padding)
    return base64.urlsafe_b64decode(data).decode('utf-8')


def audit_jwt(jwt_token, target_url):
    """纯离线 HMAC-SHA256 弱密钥碰撞引擎"""
    parts = jwt_token.split('.')
    if len(parts) != 3:
        return False

    header_b64, payload_b64, signature_b64 = parts

    # 提取算法并进行 None 算法静默拦截
    try:
        header = json.loads(decode_base64url(header_b64))
        alg = header.get('alg', '').upper()

        if alg == 'NONE':
            print(f"\n[!] 发现高危漏洞：目标接口允许 None 算法！({target_url})")
            return True

        if alg != 'HS256':
            return False  # 非对称加密静默跳过

    except Exception:
        return False

    # 还原服务器底层的签名计算形态 (转换为 Bytes)
    msg_to_sign = f"{header_b64}.{payload_b64}".encode('utf-8')

    # 加载字典进行离线并发碰撞
    try:
        with open('dict/passwords.txt', 'r', encoding='utf-8') as f:
            for line in f:
                secret = line.strip()
                if not secret:
                    continue

                # 核心底层加密公式
                calculated_hmac = hmac.new(secret.encode('utf-8'), msg_to_sign, hashlib.sha256).digest()
                # 重新封装为 JWT 规范的 Base64Url 字符串
                calculated_signature = base64.urlsafe_b64encode(calculated_hmac).decode('utf-8').rstrip('=')

                if calculated_signature == signature_b64:
                    print("\n" + "=" * 50)
                    print(f"[!] 发现致命漏洞！目标存在 JWT 弱密钥")
                    print(f"[*] 目标接口: {target_url}")
                    print(f"[*] 成功破解 Secret Key: {secret}")
                    print("=" * 50 + "\n")
                    return True
    except FileNotFoundError:
        print("[-] 错误：未找到字典文件 dict/passwords.txt，请检查路径。")

    return False