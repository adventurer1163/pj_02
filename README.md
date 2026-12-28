# Python Terminal App

一個以 Python 3.12 開發的 Windows 終端機互動式應用程式範例。

專案採用 Controller、Model、ViewModel 與 View 分層架構，支援固定時間步進迴圈、設定檔載入、鍵盤操作及終端機畫面渲染。可進入編輯模式修改文字，也可透過選單結束程式。

主要功能：

- 以 20 TPS 更新、60 FPS 渲染
- 使用 `pynput` 偵測鍵盤輸入
- 使用 Pydantic 驗證 `config.json`
- 記錄執行日誌至 `logs/log.log`

執行方式：

```bash
python run.py

