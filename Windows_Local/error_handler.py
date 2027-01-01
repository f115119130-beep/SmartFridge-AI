import sqlite3, httpx


def explain(err):
    if isinstance(err, sqlite3.Error):
        return "無法存取庫存，請確認資料夾可寫且資料庫未鎖定。請勿刪除庫存。"
    if isinstance(err, httpx.TimeoutException):
        return "連線逾時，請先核對庫存後再試。"
    if isinstance(err, httpx.HTTPError):
        return "網路連線失敗，請檢查連線後再試。"
    return str(err) if type(err) == ValueError else "請核對輸入，並檢查網路與模型設定。"
