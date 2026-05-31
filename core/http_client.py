# core/http_client.py
import requests
import allure
from core.result import Result
from config.settings import config
from common.logger import logger


class HttpClient:
    """HTTP 请求封装，支持 token 自动附加到 Authorization 头（Bearer 前缀）"""
    _instance = None
    _token = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        self.base_url = config.BASE_URL
        self.timeout = config.TIMEOUT
        self.session = requests.Session()

    @classmethod
    def set_token(cls, token: str):
        """设置全局 token（纯 token 字符串，不含 Bearer 前缀）"""
        cls._token = token

    @classmethod
    def get_token(cls):
        return cls._token

    def _get_headers(self, custom_headers=None):
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        if self._token:
            # 统一添加 Bearer 前缀，符合 Mall 项目的 JWT 认证规范
            headers["Authorization"] = f"Bearer {self._token}"
        if custom_headers:
            headers.update(custom_headers)
        return headers

    def _request(self, method, url, **kwargs):
        full_url = f"{self.base_url}{url}"
        headers = self._get_headers(kwargs.pop("headers", None))
        kwargs["headers"] = headers
        kwargs["timeout"] = self.timeout

        # ---------- 打印请求详情 ----------
        print(f"\n{'=' * 60}")
        print(f"[请求] {method.upper()} {full_url}")
        print(f"[请求头] {headers}")
        # 打印请求体（JSON 或 data）
        if 'json' in kwargs:
            print(f"[请求体(JSON)] {kwargs['json']}")
        elif 'data' in kwargs:
            print(f"[请求体(data)] {kwargs['data']}")
        elif 'params' in kwargs:
            print(f"[请求参数(params)] {kwargs['params']}")
        # ---------------------------------

        try:
            with allure.step(f"{method.upper()} {url}"):
                response = self.session.request(method, full_url, **kwargs)

                # ---------- 打印响应详情 ----------
                print(f"[响应] 状态码: {response.status_code}")
                # 尝试格式化 JSON 输出
                try:
                    resp_json = response.json()
                    import json
                    print(f"[响应体] {json.dumps(resp_json, ensure_ascii=False, indent=2)}")
                except:
                    print(f"[响应体] {response.text}")
                print(f"{'=' * 60}\n")
                # ---------------------------------

                # 添加请求和响应信息到 allure 报告
                allure.attach(
                    f"请求URL: {full_url}\n请求头: {headers}\n请求体: {kwargs.get('json', kwargs.get('params', ''))}",
                    name="请求详情", attachment_type=allure.attachment_type.TEXT)
                allure.attach(f"响应状态码: {response.status_code}\n响应体: {response.text}",
                              name="响应详情", attachment_type=allure.attachment_type.TEXT)

                logger.info(f"请求 {method.upper()} {full_url} -> 状态码 {response.status_code}")

                # 尝试解析 JSON
                try:
                    resp_json = response.json()
                    if response.status_code == 200:
                        return Result(success=True, data=resp_json, status_code=response.status_code)
                    else:
                        return Result(success=False, data=resp_json, message=f"HTTP {response.status_code}",
                                      status_code=response.status_code)
                except:
                    return Result(success=False, data=response.text, message="非JSON响应",
                                  status_code=response.status_code)
        except Exception as e:
            logger.error(f"请求异常: {e}")
            print(f"[请求异常] {e}")
            return Result(success=False, message=str(e), status_code=None)

    def get(self, url, **kwargs):
        return self._request("get", url, **kwargs)

    def post(self, url, **kwargs):
        return self._request("post", url, **kwargs)

    def put(self, url, **kwargs):
        return self._request("put", url, **kwargs)

    def delete(self, url, **kwargs):
        return self._request("delete", url, **kwargs)


# 全局单例实例
http_client = HttpClient()