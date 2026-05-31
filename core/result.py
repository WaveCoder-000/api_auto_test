class Result:
    """统一封装接口返回结果"""
    def __init__(self, success: bool, data=None, message: str = "", status_code: int = None):
        self.success = success
        self.data = data
        self.message = message
        self.status_code = status_code

    def __repr__(self):
        return f"Result(success={self.success}, message={self.message}, data={self.data}, status_code={self.status_code})"