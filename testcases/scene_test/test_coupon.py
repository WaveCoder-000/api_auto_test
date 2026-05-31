"""
文件名：test_coupon.py
功能：优惠券模块的全生命周期集成测试
描述：验证优惠券从创建到删除的完整业务流程是否正常
"""

import allure  # 导入 Allure 报告框架，用于生成美观的测试报告
import pytest  # 导入 Pytest 测试框架
from api.coupon_api import CouponAPI  # 导入底层 API 接口
import yaml  # 用于读取 YAML 格式的数据文件
import os  # 用于处理文件路径


def load_coupon_data():
    """
    辅助函数：加载外部测试数据
    将测试数据存放在 YAML 文件中，避免硬编码，提高脚本可维护性。
    """
    # 1. 构建数据文件路径：当前文件的上一级目录下的 /data/coupon_data.yaml
    data_path = os.path.join(os.path.dirname(__file__), "../..", "data/scene_test_data", "coupon_data.yaml")

    # 2. 以 UTF-8 编码打开文件并读取内容
    with open(data_path, 'r', encoding='utf-8') as f:
        # 使用 yaml.safe_load 解析 YAML 字符串为 Python 字典
        return yaml.safe_load(f)


@allure.feature("优惠券模块")  # Allure 标记：定义测试功能模块名称
@allure.story("闭环测试")  # Allure 标记：定义测试故事/场景名称
class TestCouponFlow:
    """
    测试类：优惠券业务流程测试
    """

    @allure.title("优惠券完整生命周期测试（创建-查询-详情-修改-删除）")
    def test_coupon_lifecycle(self):
        """
        测试用例：验证优惠券的完整生命周期
        包含：创建 -> 查询列表 -> 查看详情 -> 修改 -> 删除 -> 验证删除
        """

        # --- 1. 准备测试数据 ---
        # 从 YAML 文件中读取创建优惠券所需的参数
        create_data = load_coupon_data()["create_data"]

        # --- 2. 第一步：创建优惠券 ---
        with allure.step("创建优惠券"):
            # 调用 API 发送创建请求
            create_res = CouponAPI.create_coupon(create_data)

            # 断言 1：检查 HTTP 请求是否成功（网络层面）
            assert create_res.success, f"创建失败: {create_res.message}"

            # 断言 2：检查业务逻辑是否成功（假设 code 200 代表业务成功）
            assert create_res.data.get("code") == 200, f"创建接口业务码错误: {create_res.data}"

        # --- 3. 第二步：查询列表并获取 ID ---
        with allure.step("分页查询优惠券列表，获取新创建的优惠券ID"):
            # 1. 调用查询列表接口
            #    参数说明：页码=1，页大小=20，通过名称和类型进行模糊匹配
            list_res = CouponAPI.list_coupons(
                page_num=1,
                page_size=20,
                name=create_data["name"],
                type=create_data.get("type")
            )

            # 断言：检查查询是否成功
            assert list_res.success, f"查询列表失败: {list_res.message}"
            assert list_res.data.get("code") == 200, f"查询列表业务码错误: {list_res.data}"

            # 2. 从返回的数据中提取列表数据
            items = list_res.data.get("data", {}).get("list", [])

            # 3. 在列表中过滤出我们刚刚创建的那条数据（通过名称匹配）
            matched = [item for item in items if item.get("name") == create_data["name"]]

            # 断言：必须找到匹配的数据
            assert matched, f"未找到名称为 {create_data['name']} 的优惠券"

            # 4. 获取该优惠券的 ID（这是后续步骤的关键）
            coupon_id = matched[0].get("id")
            assert coupon_id, "获取到的优惠券ID为空"

            # 5. 将获取到的 ID 添加到 Allure 报告中，方便调试
            allure.attach(str(coupon_id), name="获取到的优惠券ID", attachment_type=allure.attachment_type.TEXT)

        # --- 4. 第三步：获取详情 ---
        with allure.step("获取优惠券详情"):
            # 调用详情接口，传入上一步获取的 ID
            detail_res = CouponAPI.get_coupon_detail(coupon_id)

            # 断言：检查接口是否成功
            assert detail_res.success
            assert detail_res.data.get("code") == 200

            # 提取详情数据
            detail = detail_res.data.get("data", {})

            # 断言：验证详情中的名称与创建时的名称一致（数据一致性校验）
            assert detail.get("name") == create_data["name"], "详情名称与创建不一致"

        # --- 5. 第四步：修改优惠券 ---
        with allure.step("修改优惠券"):
            # 1. 从数据文件中读取修改用的字段（通常只包含需要变更的字段）
            update_data = load_coupon_data()["update_data"]

            # 2. 构造完整的更新数据
            #    a. 复制创建时的原始数据
            #    b. 用 update_data 覆盖原有字段（例如修改名称）
            #    c. 必须带上 ID 字段
            full_update_data = create_data.copy()
            full_update_data.update(update_data)
            full_update_data["id"] = coupon_id

            # 3. 调用修改接口
            update_res = CouponAPI.update_coupon(coupon_id, full_update_data)

            # 断言：检查修改是否成功
            assert update_res.success
            assert update_res.data.get("code") == 200, f"修改失败: {update_res.data}"

        # --- 6. 第五步：验证修改结果 ---
        with allure.step("验证修改结果"):
            # 再次查询详情
            detail_after_res = CouponAPI.get_coupon_detail(coupon_id)
            assert detail_after_res.success

            # 提取修改后的数据
            detail_after = detail_after_res.data.get("data", {})

            # 断言：验证名称是否变更为修改后的名称
            assert detail_after.get("name") == update_data["name"], "修改后名称未更新"

        # --- 7. 第六步：删除优惠券 ---
        with allure.step("删除优惠券"):
            del_res = CouponAPI.delete_coupon(coupon_id)
            assert del_res.success
            assert del_res.data.get("code") == 200, f"删除失败: {del_res.data}"

        # --- 8. 第七步：验证删除（逻辑校验） ---
        with allure.step("验证删除后无法获取"):
            # 尝试再次查询刚刚删除的 ID
            deleted_res = CouponAPI.get_coupon_detail(coupon_id)

            # 逻辑判断：根据业务规则，有两种删除成功的表现形式
            if deleted_res.success and deleted_res.data.get("code") == 200:
                # 情况 A：接口依然返回 200，但 data 字段为空（代表查不到数据）
                data = deleted_res.data.get("data")
                assert data is None, f"删除后 data 应为 None，实际为: {data}"
            else:
                # 情况 B：接口返回非 200（例如 404 Not Found），也视为删除成功
                # 这里不做额外断言，或者可以根据实际业务码调整
                pass