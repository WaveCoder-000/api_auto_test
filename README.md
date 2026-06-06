# Mall 电商项目接口自动化测试

## 📖 项目简介
本项目是针对 GitHub 开源项目 **[Mall](https://github.com/macrozheng/mall)** (83.8k stars) 进行的接口自动化测试框架。旨在验证商城核心业务流程（如登录、商品管理、订单流程等）的稳定性与正确性。

### 🎯 被测系统
在运行测试前，请确保已在本地成功部署以下服务：
- **后端服务**: [macrozheng/mall](https://github.com/macrozheng/mall)
- **前端页面**: [macrozheng/mall-admin-web](https://github.com/macrozheng/mall-admin-web)

---

## 🛠️ 环境准备

### 1. 安装 Python 依赖
请确保已安装 Python 环境，并在项目根目录下执行：

```bash
pip install -r requirements.txt
```
运行并生成报告
pytest testcases --alluredir=./allure-results -v -s 
清空已有的并打开 
allure generate ./allure-results -o ./allure-report --clean 
allure open ./allure-report

运行的allure报告在images下的照片


