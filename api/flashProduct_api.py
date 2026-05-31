# 导入项目核心依赖
from core.http_client import http_client  # HTTP请求客户端
from core.result import Result  # 统一的结果返回类

FALSE_CREATE_PATH="/flashProductRelation/create"
FALSE_DELETE_PATH="/flashProductRelation/delete/{id}"
FALSE_LIST_PATH="/flashProductRelation/list"
FALSE_UPDATE_PATH="/flashProductRelation/update/{id}"
FALSE_DETAIL_PATH="/flashProductRelation/{id}"

class FlashProAPI:
    @staticmethod
    def create_flashPro(flash_data: list) -> Result:
        return http_client.post(FALSE_CREATE_PATH, json=flash_data)

    @staticmethod
    def delete_flashPro(flash_id: list) -> Result:
        url =FALSE_DELETE_PATH.format(id=flash_id)
        return http_client.post(url)

    @staticmethod
    def list_flashPro(flashPromotionId: int, flashPromotionSessionId: int, pageNum: int = 1,
                      pageSize: int = 5) -> Result:
        params = {
            "flashPromotionId": flashPromotionId,
            "flashPromotionSessionId": flashPromotionSessionId,  # 去掉末尾空格
            "pageNum": pageNum,
            "pageSize": pageSize
        }
        return http_client.get(FALSE_LIST_PATH, params=params)

    @staticmethod
    def update_flashPro(flash_id:int,flash_data: dict) -> Result:
        url =FALSE_UPDATE_PATH.format(id=flash_id)
        return http_client.post(url, json=flash_data)


    @staticmethod
    def get_flashPro_detail(flash_id:int) -> Result:
        url =FALSE_DETAIL_PATH.format(id=flash_id)
        return http_client.get(url)











