import allure
import pytest
from api.flashProduct_api import FlashProAPI
import yaml
import os

#对数组的处理
def load_flash_data():
    data_path = os.path.join(os.path.dirname(__file__), "../..", "data/scene_test_data", "flashProduct_data.yaml")
    with open(data_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f.read())

@allure.feature("限时购活动管理")
@allure.story("闭环测试")
class TestFlash:
    @allure.title("限时购活动管理完整生命周期测试（创建-查询-详情-修改-删除）")
    def test_flash_lifecycle(self):
        # 注意：create_data 是列表（数组）
        create_data_list = load_flash_data()["create_data"]
        assert isinstance(create_data_list, list) and len(create_data_list) > 0, "create_data 应为非空数组"
        create_item = create_data_list[0]  # 取第一个关联对象

        # 1. 创建
        with allure.step("创建限时活动"):
            create_res = FlashProAPI.create_flashPro(create_data_list)  # 注意：传入数组
            assert create_res.success, f"创建失败: {create_res.message}"
            assert create_res.data.get("code") == 200, f"创建接口业务码错误：{create_res.data}"

        # 2. 查询列表，获取新创建的活动ID（使用创建时的 flashPromotionId 和 flashPromotionSessionId）
        with allure.step("分页查询限时活动列表，获取新创建的限时活动ID"):
            list_res = FlashProAPI.list_flashPro(
                flashPromotionId=create_item["flashPromotionId"],
                flashPromotionSessionId=create_item["flashPromotionSessionId"]
            )
            assert list_res.success, f"查询列表失败：{list_res.message}"
            assert list_res.data.get("code") == 200, f"查询列表业务失败：{list_res.data}"

            items = list_res.data.get("data", {}).get("list", [])
            # 根据 productId 匹配
            matched = [item for item in items if item.get("productId") == create_item["productId"]]
            assert matched, f"未找到 productId={create_item['productId']} 的关联记录"
            flash_id = matched[0].get("id")
            assert flash_id, "获取到的关联记录id为空"
            allure.attach(str(flash_id), name="获得关联记录ID", attachment_type=allure.attachment_type.TEXT)

        # 3. 获取详情
        with allure.step("获取活动详情"):
            detail_res = FlashProAPI.get_flashPro_detail(flash_id)
            assert detail_res.success, f"获取详情失败：{detail_res.message}"
            assert detail_res.data.get("code") == 200
            detail = detail_res.data.get("data", {})
            # 验证关键字段
            assert detail.get("productId") == create_item["productId"], "商品ID不匹配"
            assert detail.get("flashPromotionId") == create_item["flashPromotionId"], "活动ID不匹配"
            assert detail.get("flashPromotionSessionId") == create_item["flashPromotionSessionId"], "场次ID不匹配"

        # 4. 修改活动
        with allure.step("修改活动"):
            update_data_list = load_flash_data()["update_data"]
            assert isinstance(update_data_list, list) and len(update_data_list) > 0
            update_item = update_data_list[0]

            # 基于创建时的数据复制一份（避免修改原数据）
            full_update_data = create_item.copy()
            # 用 update_item 中的字段覆盖（只覆盖存在的键）
            full_update_data.update(update_item)
            # 将 ID 替换为真实 ID（从列表查询得到）
            full_update_data["id"] = flash_id

            update_res = FlashProAPI.update_flashPro(flash_id, full_update_data)
            assert update_res.success, f"修改请求失败: {update_res.message}"
            assert update_res.data.get("code") == 200, f"修改失败: {update_res.data}"

        # 5. 验证修改结果
        with allure.step("验证修改结果"):
            detail_after_res = FlashProAPI.get_flashPro_detail(flash_id)
            assert detail_after_res.success
            detail_after = detail_after_res.data.get("data", {})
            # 验证修改的字段（例如 sort）
            assert detail_after.get("sort") == update_item.get("sort"), f"修改后sort未更新，期望{update_item.get('sort')}，实际{detail_after.get('sort')}"

        # 6. 删除活动
        with allure.step("删除活动"):
            del_res = FlashProAPI.delete_flashPro(flash_id)
            assert del_res.success, f"删除请求失败: {del_res.message}"
            assert del_res.data.get("code") == 200, f"删除失败: {del_res.data}"

        # 7. 验证删除后无法获取
        with allure.step("验证删除后无法获取"):
            deleted_res = FlashProAPI.get_flashPro_detail(flash_id)
            if deleted_res.success and deleted_res.data.get("code") == 200:
                data = deleted_res.data.get("data")
                assert data is None, f"删除后 data 应为 None，实际为：{data}"
            else:
                pass