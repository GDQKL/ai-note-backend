import requests
import json

# 1. 先登录，获取 token
login_url = "http://127.0.0.1:8000/users/login"
login_data = {
    "username": "姬如雪",
    "password": "123456"
}

response = requests.post(login_url, json=login_data)
print("登录响应:", response.status_code)
print("登录响应内容:", response.text)

if response.status_code == 200:
    token = response.json().get("access_token")
    print("\n获取到的 token:", token)
    
    # 2. 用 token 访问 /users/me
    me_url = "http://127.0.0.1:8000/users/me"
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    me_response = requests.get(me_url, headers=headers)
    print("\n获取用户信息响应:", me_response.status_code)
    print("获取用户信息内容:", me_response.text)
else:
    print("登录失败，请检查用户名和密码")