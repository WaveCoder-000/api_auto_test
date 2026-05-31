import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # 基础地址
    BASE_URL = os.getenv("BASE_URL", "http://localhost:8080")
    # 超时时间（秒）
    TIMEOUT = int(os.getenv("TIMEOUT", 10))
    # 登录路径
    LOGIN_PATH = "/admin/login"
    # 测试账号（修改环境变量名，避免与 Windows 系统 USERNAME 冲突）
    USERNAME = os.getenv("ADMIN_USERNAME", "admin")   # 关键修改
    PASSWORD = os.getenv("ADMIN_PASSWORD", "macro123")


config = Config()