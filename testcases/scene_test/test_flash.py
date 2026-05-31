import allure
import pytest
from api.flash_api import FlashAPI  # 修正：类名拼写错误 (FalshAPI -> FlashAPI)
import yaml
import os


def load_flash_data():
    data_path = os.path.join(os.path.dirname(__file__), "../..", "data/scene_test_data", "flash_data.yaml")
    with open(data_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f.read())


@allure.feature("限时购活动管理")
@allure.story("闭环测试")
class TestFlash:
    @allure.title("限时购活动管理完整生命周期测试（创建-查询-详情-修改-删除）")
    def test_flash_lifecycle(self):
        create_data = load_flash_data()["create_data"]

        # 1. 创建
        with allure.step("创建限时活动"):
            create_res = FlashAPI.create_flash(create_data)  # 修正类名
            assert create_res.success, f"创建失败: {create_res.message}"
            assert create_res.data.get("code") == 200, f"创建接口业务码错误：{create_res.data}"

        # 2. 查询列表，获取新创建的活动ID
        with allure.step("分页查询限时活动列表，获取新创建的限时活动ID"):
            list_res = FlashAPI.list_flash(page_num=1, page_size=10)  # 修正类名
            assert list_res.success, f"查询列表失败：{list_res.message}"
            assert list_res.data.get("code") == 200, f"查询列表业务失败：{list_res.data}"
            items = list_res.data.get("data", {}).get("list", [])#如果没拿到就返回空(   {}或者[]  )
            #匹配找新建的    create_data["title"]：从创建活动时使用的数据字典中取出 title 的值
            matched = [item for item in items if item.get("title") == create_data["title"]]
            assert matched, f"未找到名称为 {create_data['title']} 的活动"
            flash_id = matched[0].get("id")
            assert flash_id, "获取到的限时活动id为空"
            allure.attach(str(flash_id), name="获得限时活动ID",attachment_type=allure.attachment_type.TEXT)  # 修正：title -> name
            #allure.attach() 方法用于添加附件，其完整签名为 下面    attachment_type：告诉 Allure 如何解析和展示 body 的内容
            # allure.attach(body, name, attachment_type, extension)

        # 3. 获取详情
        with allure.step("获取活动详情"):
            detail_res = FlashAPI.get_flash_detail(flash_id)  # 修正类名
            assert detail_res.success, f"获取详情失败：{detail_res.message}"  # 修正拼写 sucess -> success
            assert detail_res.data.get("code") == 200
            detail = detail_res.data.get("data", {})  # 修正：接口返回 data 字段，不是 detail
            assert detail.get("title") == create_data["title"], "详情名称与创建不一致"

        # 4. 修改活动
        with allure.step("修改活动"):
            update_data = load_flash_data()["update_data"]
            # 通过.copy()创建一个浅拷贝，得到一个内容相同但独立的新字典
            full_update_data = create_data.copy()
            # 用 update_data 中的键值对更新 full_update_data。如果 update_data 中有与 create_data 相同的键（如 title），则覆盖为新值；如果键不存在，则新增。
            full_update_data.update(update_data)
            full_update_data["id"] = flash_id

            update_res = FlashAPI.update_flash(flash_id, full_update_data)  # 修正类名
            assert update_res.success
            assert update_res.data.get("code") == 200, f"修改失败: {update_res.data}"

        # 5. 验证修改结果
        with allure.step("验证修改结果"):
            detail_after_res = FlashAPI.get_flash_detail(flash_id)
            assert detail_after_res.success
            detail_after = detail_after_res.data.get("data", {})
            assert detail_after.get("title") == update_data["title"], "修改后名称未更新"

        with allure.step("修改活动状态为上线"):
            status_res = FlashAPI.update_flash_status(flash_id, status=1)
            assert status_res.success
            assert status_res.data.get("code") == 200

        # 6. 删除活动
        with allure.step("删除活动"):
            del_res = FlashAPI.delete_flash(flash_id)
            assert del_res.success
            assert del_res.data.get("code") == 200, f"删除失败: {del_res.data}"

        # 7. 验证删除后无法获取
        with allure.step("验证删除后无法获取"):
            deleted_res = FlashAPI.get_flash_detail(flash_id)
            # 根据实际业务：删除后查询详情应返回 data = None
            if deleted_res.success and deleted_res.data.get("code") == 200:
                data = deleted_res.data.get("data")
                assert data is None, f"删除后 data 应为 None，实际为：{data}"
            else:
                pass  # 其他状态码也视为删除成功
