from flask import Flask, request, jsonify
import jwt
import datetime

app = Flask(__name__)

# 【核心漏洞点】：开发人员违规使用极弱的 Secret Key
WEAK_SECRET_KEY = "123456"


@app.route('/api/login', methods=['POST'])
def login():
    """模拟企业的登录鉴权接口"""
    data = request.get_json()

    # 模拟合法的测试账号
    if data and data.get('username') == 'admin' and data.get('password') == 'password':
        # 签发 JWT
        payload = {
            'user_id': 886,
            'role': 'admin',
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=1)
        }
        token = jwt.encode(payload, WEAK_SECRET_KEY, algorithm='HS256')

        print("[+] 靶场：接收到合法请求，已下发高权限 JWT。")
        return jsonify({
            "code": 200,
            "msg": "success",
            "data": {"token": token}
        })

    return jsonify({"code": 401, "msg": "Unauthorized"}), 401


if __name__ == '__main__':
    print("[*] 漏洞靶场已启动，监听地址: http://127.0.0.1:5000/api/login")
    app.run(port=5000)