def success_response(data):
    """
    成功响应格式
    """
    return {"code": 0, "msg": "success", "data": data}


def error_response(code, msg):
    """
    错误响应格式
    """
    return {"code": code, "msg": msg, "data": {}}