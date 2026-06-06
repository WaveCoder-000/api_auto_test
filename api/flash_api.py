# 导入项目核心依赖
from core.http_client import http_client  # HTTP请求客户端
from core.result import Result  # 统一的结果返回类

FALSE_CREATE_PATH="/flash/create"
FALSE_DELETE_PATH="/flash/delete/{id}"
FALSE_LIST_PATH="/flash/list"
FALSE_UPDATE_PATH="/flash/update/{id}"
FALSE_DETAIL_PATH="/flash/{id}"
FLASH_UPDATE_STATUS_PATH="/flash/update/status/{id}"

class FlashAPI:
    @staticmethod
    def create_flash(flash_data: dict) -> Result:
        return http_client.post(FALSE_CREATE_PATH, json=flash_data)#转换为json格式

    @staticmethod
    def delete_flash(flash_id: int) -> Result:
        #在 delete_flash 方法中，先定义 url 变量再调用 http_client.post(url)，
        # 主要是因为接口路径中包含动态的 {id} 占位符，需要先将其替换为实际的活动 ID
        #format的用法
        url =FALSE_DELETE_PATH.format(id=flash_id)
        return http_client.post(url)



    @staticmethod
    def list_flash(page_num:int =1, page_size:int=20) -> Result:
        params = {
            "pageNum": page_num,
            "pageSize": page_size
        }
        return http_client.get(FALSE_LIST_PATH, params=params)

    @staticmethod
    def update_flash(flash_id:int,flash_data: dict) -> Result:
        url =FALSE_UPDATE_PATH.format(id=flash_id)
        return http_client.post(url, json=flash_data)


    @staticmethod
    def get_flash_detail(flash_id:int) -> Result:
        url =FALSE_DETAIL_PATH.format(id=flash_id)
        return http_client.get(url)

    #修改状态
    @staticmethod
    def update_flash_status(flash_id: int, status: int) -> Result:
        """
        修改限时活动的上下线状态
        :param flash_id: 活动ID
        :param status: 状态值，例如 0-下线，1-上线
        :return: Result 对象
        """
        url = FLASH_UPDATE_STATUS_PATH.format(id=flash_id)
        # 查询参数通过 params 传递
        params = {"status": status}
        return http_client.post(url, params=params)









