import pytest
from api.login_api import LoginAPI
from config.settings import config
from common.logger import logger
from core.http_client import http_client

@pytest.fixture(scope="session", autouse=True)
def global_login():
    """整个测试会话开始时登录一次，设置 token"""
    logger.info("开始执行登录，获取全局 token")
    result = LoginAPI.login(config.USERNAME, config.PASSWORD)
    if not result.success:
        raise Exception(f"登录失败，无法继续测试: {result.message}")
    logger.info("全局 token 设置成功")
    yield
    # 可选：测试结束后清理 token
    http_client.set_token(None)