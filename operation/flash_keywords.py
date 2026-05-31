from core.result import Result
from api.flash_api import FlashAPI

class FlashKeywords:
    @staticmethod
    #-> int和->bool和->Result对函数返回值类型的声明
    def create_and_get_id(flash_data:dict) -> int:
        result=FlashAPI.create_flash(flash_data)
        if result.success and result.data.get("code")==200:
            flash_id=result.data.get("data",{}).get("id")
            if flash_id:
                return flash_id
        raise Exception(f"创建限购时活动失败：{result.data}")

    @staticmethod
    def delete_by_id(flash_id:int)->bool:
        result=FlashAPI.delete_flash(flash_id)
        return result.success and result.data.get("code")==200

    @staticmethod
    def update_flash(flash_id:int,update_data:dict)->bool:
        result=FlashAPI.update_flash(flash_id,update_data)
        return result.success and result.data.get("code")==200

    @staticmethod
    def get_flash_detail(flash_id:int)->Result:
        return FlashAPI.get_flash_detail(flash_id)