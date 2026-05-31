import allure
import pytest
import yaml
import os
import time
from api.coupon_api import CouponAPI

def load_coupon_single_data():
    path = os.path.join(os.path.dirname(__file__), "../..", "data/api_test_data", "coupon_single_data.yaml")
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def replace_timestamp(data):
    ts = str(int(time.time()))
    if isinstance(data, dict):
        return {k: replace_timestamp(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [replace_timestamp(item) for item in data]
    elif isinstance(data, str):
        return data.replace("{{timestamp}}", ts)
    else:
        return data

def is_business_success(result):
    return result.success and result.data.get("code") == 200 and result.data.get("data") is not None

def assert_response(result, expected):
    resp = result.data
    actual_success = is_business_success(result)
    if "success" in expected:
        if actual_success == expected["success"]:
            pass
        else:
            if expected.get("known_issue"):
                pytest.xfail(f"已知缺陷：预期 {expected['success']}，实际 {actual_success}。响应: {resp}")
                return
            else:
                assert False, f"业务成功标志不符：预期 {expected['success']}，实际 {actual_success}。响应: {resp}"
    if "code" in expected:
        assert resp.get("code") == expected["code"], f"code不符：预期 {expected['code']}，实际 {resp.get('code')}"
    if expected.get("data_not_null"):
        assert resp.get("data") is not None, f"data应为非空，实际为 {resp.get('data')}"
    if expected.get("data_null"):
        assert resp.get("data") is None, f"data应为空，实际为 {resp.get('data')}"

# ---------- 辅助函数：根据名称查找优惠券ID（带重试） ----------
def find_coupon_id_by_name(name, max_retries=5, delay=0.5):
    """
    通过列表查询接口，按名称匹配获取优惠券ID
    :param name: 优惠券名称（应唯一）
    :param max_retries: 最大重试次数
    :param delay: 每次重试间隔（秒）
    :return: coupon_id 或 None
    """
    for _ in range(max_retries):
        time.sleep(delay)
        list_res = CouponAPI.list_coupons(page_num=1, page_size=100)
        if list_res.success and list_res.data.get("code") == 200:
            items = list_res.data.get("data", {}).get("list", [])
            for item in items:
                if item.get("name") == name:
                    return item.get("id")
    return None

# ---------- Fixture：创建临时优惠券，返回 (id, create_data) ----------
@pytest.fixture(scope="function")  # 改为 function 级别，避免正向删除影响其他用例
def created_coupon_info():
    unique_name = f"单测临时券_{int(time.time())}"
    create_data = {
        "name": unique_name,
        "type": 0,
        "platform": 1,
        "count": 10,
        "amount": 10.0,
        "perLimit": 1,
        "minPoint": 0,
        "startTime": "2026-05-31T10:00:00.000Z",
        "endTime": "2026-06-30T10:00:00.000Z",
        "useType": 0,
        "code": f"TEMP_{int(time.time())}",
        "memberLevel": 1
    }
    result = CouponAPI.create_coupon(create_data)
    assert result.success and result.data.get("code") == 200, "创建临时优惠券失败"

    # 通过名称查找ID
    coupon_id = find_coupon_id_by_name(unique_name)
    assert coupon_id is not None, f"创建后未找到优惠券，名称={unique_name}"
    yield (coupon_id, create_data)

    # 清理：删除该优惠券（如果还存在）
    for attempt in range(3):
        del_res = CouponAPI.delete_coupon(coupon_id)
        if del_res.success and del_res.data.get("code") == 200:
            break
        # 如果接口返回 404 或 400 等表示已删除，则停止重试
        if del_res.data.get("code") in (404, 400):
            break
        time.sleep(0.5)

# ---------- 1. 创建优惠券 ----------
@allure.feature("优惠券管理-单接口测试")
@allure.story("创建优惠券")
class TestCouponCreate:
    @pytest.mark.parametrize("case", load_coupon_single_data()["create_coupon"], ids=lambda x: x["name"])
    def test_create_coupon(self, case):
        data = replace_timestamp(case["data"])
        expected = case["expected"]
        result = CouponAPI.create_coupon(data)
        allure.attach(f"请求体: {data}", name="请求详情", attachment_type=allure.attachment_type.TEXT)
        allure.attach(f"响应: {result.data}", name="响应详情", attachment_type=allure.attachment_type.TEXT)

        actual_success = is_business_success(result)
        # 反向用例清理：实际成功但预期失败（后端缺陷）→ 删除产生的数据
        if actual_success and not expected.get("success", True):
            unique_name = data.get("name")
            if unique_name:
                coupon_id = find_coupon_id_by_name(unique_name)
                if coupon_id:
                    CouponAPI.delete_coupon(coupon_id)

        assert_response(result, expected)

# ---------- 2. 查询列表 ----------
@allure.feature("优惠券管理-单接口测试")
@allure.story("查询列表")
class TestCouponList:
    @pytest.mark.parametrize("case", load_coupon_single_data()["list_coupon"], ids=lambda x: x["name"])
    def test_list_coupons(self, case):
        params = case["data"]
        expected = case["expected"]
        page_num = params.get("pageNum", 1)
        page_size = params.get("pageSize", 20)
        name = params.get("name")
        result = CouponAPI.list_coupons(page_num=page_num, page_size=page_size, name=name)
        allure.attach(f"请求参数: {params}", name="请求详情", attachment_type=allure.attachment_type.TEXT)
        allure.attach(f"响应: {result.data}", name="响应详情", attachment_type=allure.attachment_type.TEXT)
        assert_response(result, expected)

# ---------- 3. 详情查询 ----------
@allure.feature("优惠券管理-单接口测试")
@allure.story("详情查询")
class TestCouponDetail:
    def test_detail_positive(self, created_coupon_info):
        coupon_id, _ = created_coupon_info
        result = CouponAPI.get_coupon_detail(coupon_id)
        assert_response(result, {"success": True, "code": 200, "data_not_null": True})

    @pytest.mark.parametrize("case", load_coupon_single_data()["detail_coupon"], ids=lambda x: x["name"])
    def test_detail_negative(self, case):
        coupon_id = case["data"]["id"]
        expected = case["expected"]
        result = CouponAPI.get_coupon_detail(coupon_id)
        allure.attach(f"请求ID: {coupon_id}", name="请求详情", attachment_type=allure.attachment_type.TEXT)
        allure.attach(f"响应: {result.data}", name="响应详情", attachment_type=allure.attachment_type.TEXT)
        assert_response(result, expected)

# ---------- 4. 修改优惠券 ----------
@allure.feature("优惠券管理-单接口测试")
@allure.story("修改优惠券")
class TestCouponUpdate:
    def test_update_positive(self, created_coupon_info):
        coupon_id, create_data = created_coupon_info
        update_data = create_data.copy()
        update_data["id"] = coupon_id
        update_data["name"] = "修改后的名称"
        update_data["amount"] = 99.9
        result = CouponAPI.update_coupon(coupon_id, update_data)
        assert_response(result, {"success": True, "code": 200, "data_not_null": True})

    @pytest.mark.parametrize("case", load_coupon_single_data()["update_coupon"], ids=lambda x: x["name"])
    def test_update_negative(self, case):
        data = replace_timestamp(case["data"])
        coupon_id = data["id"]
        expected = case["expected"]
        result = CouponAPI.update_coupon(coupon_id, data)
        allure.attach(f"请求体: {data}", name="请求详情", attachment_type=allure.attachment_type.TEXT)
        allure.attach(f"响应: {result.data}", name="响应详情", attachment_type=allure.attachment_type.TEXT)
        assert_response(result, expected)

# ---------- 5. 删除优惠券 ----------
@allure.feature("优惠券管理-单接口测试")
@allure.story("删除优惠券")
class TestCouponDelete:
    def test_delete_positive(self, created_coupon_info):
        coupon_id, _ = created_coupon_info
        result = CouponAPI.delete_coupon(coupon_id)
        assert_response(result, {"success": True, "code": 200, "data_not_null": True})
        # 注意：删除后 fixture 清理时会再次尝试删除，由于已删除会收到 404/400，清理逻辑会安全退出

    @pytest.mark.parametrize("case", load_coupon_single_data()["delete_coupon"], ids=lambda x: x["name"])
    def test_delete_negative(self, case):
        coupon_id = case["data"]["id"]
        expected = case["expected"]
        result = CouponAPI.delete_coupon(coupon_id)
        allure.attach(f"请求ID: {coupon_id}", name="请求详情", attachment_type=allure.attachment_type.TEXT)
        allure.attach(f"响应: {result.data}", name="响应详情", attachment_type=allure.attachment_type.TEXT)
        assert_response(result, expected)