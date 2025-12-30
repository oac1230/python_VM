import time
from playwright.sync_api import sync_playwright
from playwright_stealth import stealth_sync

def run_thsr_booking():
    with sync_playwright() as p:
        # 啟動瀏覽器 (headless=False 才能看到畫面操作)
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={'width': 1280, 'height': 800},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        # 啟用隱身模式，避免被偵測為機器人
        stealth_sync(page)

        print("正在前往高鐵訂票系統...")
        page.goto("https://irs.thsrc.com.tw/IMINT/")

        # 1. 處理可能出現的 Cookie 或是隱私權同意視窗
        try:
            if page.is_visible("#is-cookies-ok"):
                page.click("#is-cookies-ok")
        except:
            pass

        # 2. 設定訂票參數 (請根據需求修改)
        start_station = "台北"    # 起點
        dest_station = "左營"     # 終點
        outbound_date = "2024-06-20" # 乘車日期 (範例格式)
        
        print(f"設定行程：{start_station} -> {dest_station}")

        # 選擇起點
        page.select_option("select[name='selectStartStation']", label=start_station)
        # 選擇終點
        page.select_option("select[name='selectDestinationStation']", label=dest_station)
        
        # 3. 處理日期 (高鐵網頁通常會開啟小月曆，直接填寫 input 或選擇)
        # 這裡建議手動點選，或是利用 codegen 錄製確切的 selector
        # page.fill("#toTimeInputField", outbound_date)

        # 4. 關鍵步驟：驗證碼
        print("-" * 30)
        print("💡 請在瀏覽器視窗中完成以下操作：")
        print("1. 輸入圖形驗證碼")
        print("2. 點擊『開始查詢』按鈕")
        print("-" * 30)

        # 這裡使用等待元素消失或出現來判斷使用者是否已進入下一頁
        # 等待「車次選擇」頁面的特定元素出現 (例如車次列表)
        try:
            # 這裡設定等待 60 秒讓使用者操作
            page.wait_for_selector(".train-number", timeout=60000)
            print("偵測到車次列表，繼續自動化流程...")
        except Exception as e:
            print("等待超時或操作有誤，請檢查瀏覽器視窗。")
            browser.close()
            return

        # 5. 選擇車次 (範例：選擇第一班車)
        # 注意：實際 ID 或 Class 可能隨網頁更新變動
        page.click("input[type='submit'][value='確定']") # 假設已經選好車次點擊確定

        # 6. 填寫個人資訊
        print("請填寫身分證字號與電話...")
        # page.fill("#idNumber", "A123456789")
        # page.fill("#mobilePhone", "0912345678")

        print("腳本暫停中，請完成最後訂購動作。")
        time.sleep(100) # 保持瀏覽器開啟

if __name__ == "__main__":
    run_thsr_booking()