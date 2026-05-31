"""
文件名：coupon_keywords.py
功能：优惠券业务的关键字封装层
作用：将API接口转化为具体的业务操作，供测试用例直接调用
"""

# 导入依赖
from api.coupon_api import CouponAPI  # 导入底层API
from core.result import Result  # 导入结果类型


class CouponKeywords:
    """
    优惠券业务操作的关键字类
    提供了创建、删除、修改、查询等核心业务方法
    """

    @staticmethod
    def create_and_get_id(coupon_data: dict) -> int:
        """
        业务场景：创建优惠券并自动提取ID
        这是自动化测试中最常用的方法，解决了“先创建再删除”的ID依赖问题。

        Args:
            coupon_data (dict): 包含优惠券配置的字典

        Returns:
            int: 创建成功的优惠券ID

        Raises:
            Exception: 如果创建失败或响应格式错误，抛出异常中断流程
        """
        # 1. 调用API层的创建方法
        result = CouponAPI.create_coupon(coupon_data)

        # 2. 核心业务判断：双重校验
        #    a. 校验HTTP网络请求是否成功 (result.success)
        #    b. 校验业务逻辑是否成功 (假设后端返回 code:200 代表业务成功)
        if result.success and result.data.get("code") == 200:

            # 3. 数据提取：假设后端返回结构为 {"code":200, "data":{"id":123}}
            #    1. 获取外层的 "data" 字段
            #    2. 再获取内层的 "id" 字段
            #    使用 .get() 方法防止KeyError，如果不存在则返回空字典或None
            coupon_id = result.data.get("data", {}).get("id")

            # 4. 如果成功提取到ID，直接返回
            if coupon_id:
                return coupon_id

        # 5. 如果上述任何一步失败，抛出异常并打印错误信息
        #    这样测试用例在调用时会直接报错，避免后续步骤使用无效ID
        raise Exception(f"创建优惠券失败: {result.data}")

    @staticmethod
    def delete_by_id(coupon_id: int) -> bool:
        """
        业务场景：根据ID删除优惠券

        Args:
            coupon_id (int): 需要删除的优惠券ID

        Returns:
            bool: True代表删除成功，False代表删除失败
        """
        # 1. 调用API层的删除方法
        result = CouponAPI.delete_coupon(coupon_id)

        # 2. 直接返回业务逻辑判断结果
        #    只有当网络成功 且 业务返回code=200时，才认为删除成功
        return result.success and result.data.get("code") == 200

    @staticmethod
    def update_coupon(coupon_id: int, update_data: dict) -> bool:
        """
        业务场景：修改优惠券信息

        Args:
            coupon_id (int): 需要修改的优惠券ID
            update_data (dict): 需要更新的数据

        Returns:
            bool: True代表修改成功，False代表修改失败
        """
        # 1. 调用API层的修改方法
        result = CouponAPI.update_coupon(coupon_id, update_data)

        # 2. 返回业务逻辑判断结果
        return result.success and result.data.get("code") == 200

    @staticmethod
    def get_coupon_detail(coupon_id: int) -> Result:
        """
        业务场景：查询优惠券详情
        注意：此方法没有做业务断言，直接返回原始Result对象。
        原因：查询通常用于断言数据准确性，需要在测试用例层进行具体的值对比。

        Args:
            coupon_id (int): 需要查询的优惠券ID

        Returns:
            Result: 原始的响应结果对象，包含code, data等信息
        """
        # 直接透传请求，不做成功/失败的强制判断
        return CouponAPI.get_coupon_detail(coupon_id)