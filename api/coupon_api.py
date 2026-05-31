"""
文件名：coupon_api.py
功能：优惠券模块的API接口封装
"""

# 导入项目核心依赖
from core.http_client import http_client  # HTTP请求客户端
from core.result import Result  # 统一的结果返回类

# ==========================================
# 1. 优惠券模块接口路径常量定义
# 将URL硬编码提取为常量，便于维护
# ==========================================
COUPON_CREATE_PATH = "/coupon/create"  # 创建优惠券接口
COUPON_DELETE_PATH = "/coupon/delete/{id}"  # 删除优惠券接口 (路径参数id)
COUPON_LIST_PATH = "/coupon/list"  # 查询优惠券列表接口
COUPON_UPDATE_PATH = "/coupon/update/{id}"  # 修改优惠券接口 (路径参数id)
COUPON_DETAIL_PATH = "/coupon/{id}"  # 获取优惠券详情接口 (路径参数id)


class CouponAPI:
    """
    优惠券业务模块的API封装类
    使用静态方法，无需实例化即可直接调用
    """

    @staticmethod
    def create_coupon(coupon_data: dict) -> Result:
        """
        创建优惠券
        Args:
            coupon_data (dict): 包含优惠券信息的字典，如面额、门槛、有效期等
        Returns:
            Result: 封装了响应数据的对象
        """
        # 使用POST方法发送JSON数据到创建接口
        return http_client.post(COUPON_CREATE_PATH, json=coupon_data)

    @staticmethod
    def delete_coupon(coupon_id: int) -> Result:
        """
        删除优惠券
        Args:
            coupon_id (int): 需要删除的优惠券ID
        Returns:
            Result: 封装了响应数据的对象
        """
        # 1. 使用 .format() 方法将 coupon_id 填充到 URL 模板中
        #    例如：将 "/coupon/delete/{id}" 变为 "/coupon/delete/1001"
        url = COUPON_DELETE_PATH.format(id=coupon_id)

        # 2. 发送 POST 请求（注意：虽然叫delete，但这里用了POST，可能是业务设计如此）
        return http_client.post(url)

    @staticmethod
    def list_coupons(page_num: int = 1, page_size: int = 20, name: str = None, type: int = None) -> Result:
        """
        分页查询优惠券列表（支持条件筛选）

        Args:
            page_num (int): 页码，默认为1
            page_size (int): 每页数量，默认为20
            name (str, optional): 优惠券名称关键字，用于模糊查询
            type (int, optional): 优惠券类型

        Returns:
            Result: 封装了响应数据的对象
        """
        # 1. 构建查询参数字典
        params = {
            "pageNum": page_num,
            "pageSize": page_size
        }

        # 2. 条件判断：如果传入了name或type，则添加到参数中
        #    这样可以实现灵活的查询（比如只查第一页，或者按名称查）
        if name is not None:
            params["name"] = name
        if type is not None:
            params["type"] = type

        # 3. 发送 GET 请求，参数通过 URL 查询字符串传递
        return http_client.get(COUPON_LIST_PATH, params=params)

    @staticmethod
    def update_coupon(coupon_id: int, coupon_data: dict) -> Result:
        """
        修改优惠券信息
        Args:
            coupon_id (int): 需要修改的优惠券ID
            coupon_data (dict): 需要更新的优惠券数据
        Returns:
            Result: 封装了响应数据的对象
        """
        # 1. 拼接包含ID的URL
        url = COUPON_UPDATE_PATH.format(id=coupon_id)

        # 2. 发送 POST 请求携带 JSON 数据进行更新
        return http_client.post(url, json=coupon_data)

    @staticmethod
    def get_coupon_detail(coupon_id: int) -> Result:
        """
        获取单个优惠券的详细信息
        Args:
            coupon_id (int): 优惠券ID
        Returns:
            Result: 封装了响应数据的对象
        """
        # 1. 拼接详情URL
        url = COUPON_DETAIL_PATH.format(id=coupon_id)

        # 2. 发送 GET 请求获取详情
        return http_client.get(url)