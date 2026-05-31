from core.result import Result
from api.flashProduct_api import FlashProAPI

class FlashKeywords:
    @staticmethod
    def create_and_get_id(flash_data:dict) -> int:
        result=FlashProAPI.create_flashPro(flash_data)
        if result.success and result.data.get("code")==200:
            flash_id=result.data.get("data",{}).get("id")

            if flash_id:
                return flash_id

        raise Exception(f"创建限购时活动失败：{result.data}")

    @staticmethod
    def delete_by_id(flash_id:int)->bool:
        result=FlashProAPI.delete_flashPro(flash_id)
        return result.success and result.data.get("code")==200

    @staticmethod
    def update_flash(flash_id:int,update_data:dict)->bool:
        result=FlashProAPI.update_flashPro(flash_id,update_data)
        return result.success and result.data.get("code")==200

    @staticmethod
    def get_flash_detail(flash_id:int)->Result:
        return FlashProAPI.get_flashPro_detail(flash_id)