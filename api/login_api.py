# api/login_api.py
from core.http_client import http_client
from config.settings import config
from core.result import Result


class LoginAPI:
    @staticmethod
    def login(username: str, password: str) -> Result:
        """
        登录接口，支持 Mall 项目返回的 JSON 格式：
        {"code":200, "data":{"tokenHead":"Bearer ", "token":"xxx"}}
        同时兼容纯文本 token 响应。
        """
        url = config.LOGIN_PATH
        payload = {"username": username, "password": password}
        result = http_client.post(url, json=payload)

        # 处理标准 Mall 登录成功响应（JSON 对象）
        if result.success and isinstance(result.data, dict):
            if result.data.get("code") == 200:
                data_obj = result.data.get("data")
                if isinstance(data_obj, dict):
                    token = data_obj.get("token")
                    if token:
                        # 只存储纯 token，不存储 tokenHead（统一在 HttpClient 中添加 "Bearer " 前缀）
                        http_client.set_token(token)
                        return Result(success=True, data=result.data, message="登录成功")
                # 兼容 data 直接为 token 字符串的情况
                elif isinstance(data_obj, str) and data_obj.count('.') == 2:
                    http_client.set_token(data_obj)
                    return Result(success=True, data=result.data, message="登录成功（data 直接为 token）")

        # 兼容纯文本 token 响应（某些版本直接返回 token 字符串）
        if result.success and isinstance(result.data, str) and result.data.count('.') == 2:
            http_client.set_token(result.data)
            return Result(success=True, data=result.data, message="登录成功（纯文本 token）")

        return Result(success=False, data=result.data, message=f"登录失败: {result.data}")