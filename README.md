# ph6d (vscinemas automation)

快速啟動指南（推薦）：

1. 進到專案目錄

   cd /Users/zhaoliting/Documents/python_VM

2. 使用 `run.sh`（會建立 venv、安裝 Playwright 與 Chromium，然後執行 `ph6d.py`）

   ./run.sh

或使用 Makefile：

- 建立 venv：

  make venv

- 安裝 Playwright 並下載瀏覽器：

  make install

- 執行腳本：

  make run

備註：
- 預期 Python 與 pip 已安裝於系統中（macOS 通常可使用 `python3`）。
- 若你要在 CI 或無頭模式運行，請在 `ph6d.py` 調整 `browser = p.chromium.launch(headless=True)`。
- 若有需要，我可以幫你把 `TARGET_MOVIE` / `TARGET_SHOWTIME` 暴露成 CLI 參數或環境變數。
## 使用說明 ✅

下面說明如何本地執行與設定（請勿把 `.env` 裝入版本控制）：

1. 建立並啟用虛擬環境（若尚未建立）

   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

2. 安裝相依套件

   ```bash
   python -m pip install -r requirements.txt
   # 若尚未安裝 playwright 的瀏覽器
   python -m playwright install
   ```

3. 建立環境變數

   ```bash
   cp .env.example .env
   # 編輯 .env，填入真實的 THSR_ID、THSR_PHONE 等值
   ```

   - 支援的環境變數：`THSR_ID`, `THSR_PHONE`, `THSR_START`, `THSR_DEST`, `THSR_DATE`。
   - **重要**：不要將 `.env` 或任何包含敏感資料的檔案推到遠端或公開儲存庫。

4. 執行腳本

   ```bash
   source venv/bin/activate
   python hi.py
   ```

5. 注意事項

- `hi.py` 預設會以 `headless=False` 開啟瀏覽器，並需要你在瀏覽器中手動完成圖形驗證（captcha）步驟。
- `playwright_stealth` 會嘗試增加難以被偵測之設定，但仍請遵守目標網站的使用條款。
- 若出現任何 browser 或 driver 錯誤，請先執行 `python -m playwright install`。

