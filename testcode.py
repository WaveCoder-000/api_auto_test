# 1
path="/delete/{id}".format(id=99)
print(path)
#打印出/delete/99
# 2
def test() -> int:
    return "hello"   # 语法上允许，但类型检查工具会报错
 # 3    items = list_res.data.get("data", {}).get("list", [])
# {
            #     "code": 200,
            #     "message": "操作成功",
            #     "data": {
            #         "pageNum": 1,
            #         "pageSize": 10,
            #         "totalPage": 1,
            #         "total": 5,
            #         "list": [
            #             {"id": 1, "title": "活动A"},
            #             {"id": 2, "title": "活动B"}
            #         ]
            #     }
            # }