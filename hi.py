"""hi.py
改進：
- 從環境變數讀取敏感資料（THSR_ID、THSR_PHONE），若未設則互動式輸入。
- 加入錯誤處理、重試邏輯與更友善的日誌輸出。
- 移除長時間的 sleep，改為由使用者按 Enter 關閉瀏覽器。
"""

import os
import time
import logging
import getpass
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
try:
    from playwright_stealth import stealth_sync
except Exception:
    stealth_sync = None

# 設定日誌
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")


def get_env_or_prompt(var_name: str, prompt_text: str, hide: bool = False) -> str:
    """從環境變數取得值，若未設定則提示使用者輸入（支援隱藏輸入）。"""
    val = os.getenv(var_name)
    if val:
        logging.info(f"使用環境變數 {var_name}")
        return val
    if hide:
        return getpass.getpass(prompt_text)
    return input(prompt_text)


def wait_for_selector_with_retries(page, selector: str, timeout: int = 60000, retries: int = 3, backoff: int = 2) -> bool:
    """在等待 selector 時允許多次重試並回退等待時間（用於比較不穩定的頁面）。"""
    for attempt in range(1, retries + 1):
        try:
            page.wait_for_selector(selector, timeout=timeout)
            return True
        except PlaywrightTimeoutError:
            logging.warning(f"等待 {selector} 超時 (嘗試 {attempt}/{retries})")
            if attempt < retries:
                time.sleep(backoff * attempt)
    return False


def run_thsr_booking():
    # 敏感資料從 env 或互動輸入取得（不會將內容寫到日誌）
    thsr_id = get_env_or_prompt("THSR_ID", "請輸入身分證字號: ")
    thsr_phone = get_env_or_prompt("THSR_PHONE", "請輸入電話號碼: ")

    start_station = os.getenv("THSR_START", "台北")
    dest_station = os.getenv("THSR_DEST", "左營")
    outbound_date = os.getenv("THSR_DATE", "2024-06-20")

    browser = None
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            context = browser.new_context(
                viewport={"width": 1280, "height": 800},
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
                ),
            )
            page = context.new_page()

            # 盡量使用 stealth，但失敗時允許繼續
            try:
                if stealth_sync:
                    stealth_sync(page)
                else:
                    logging.debug("playwright_stealth 未載入，略過 stealth_sync")
            except Exception as e:
                logging.warning(f"stealth_sync 發生錯誤，繼續執行：{e}")

            logging.info("正在前往高鐵訂票系統...")
            page.goto("https://irs.thsrc.com.tw/IMINT/")

            # 處理可能的 cookie 同意視窗
            try:
                if page.is_visible("#is-cookies-ok"):
                    page.click("#is-cookies-ok")
            except Exception:
                logging.debug("找不到 cookie 同意按鈕或點擊失敗")

            logging.info(f"設定行程：{start_station} -> {dest_station} (出發日: {outbound_date})")

            # 選擇起訖站
            try:
                page.select_option("select[name='selectStartStation']", label=start_station)
                page.select_option("select[name='selectDestinationStation']", label=dest_station)
            except Exception as e:
                logging.error(f"設定起訖站失敗：{e}")

            # 提示使用者完成驗證碼
            logging.info("請在瀏覽器視窗中完成驗證碼，並按『開始查詢』。")
            if not wait_for_selector_with_retries(page, ".train-number", timeout=60000, retries=3):
                logging.error("等待車次列表失敗，請檢查瀏覽器並重試。")
                return

            logging.info("偵測到車次列表，繼續自動化流程...")

            # 選擇車次並確定（實際 selector 可能需依頁面微調）
            try:
                page.click("input[type='submit'][value='確定']")
            except Exception:
                logging.warning("無法自動點選 '確定'，請手動操作")

            # 填寫個人資訊（若失敗則提示手動填寫）
            logging.info("將自動填寫身分證與電話（不會將內容輸出到日誌）")
            try:
                page.fill("#idNumber", thsr_id)
                page.fill("#mobilePhone", thsr_phone)
            except Exception:
                logging.warning("自動填寫個資失敗，請手動填寫")

            logging.info("腳本暫停，請完成最後訂購動作或按 Enter 關閉瀏覽器與腳本。")
            input("按 Enter 關閉瀏覽器並離開...\n")

    except Exception as e:
        logging.exception(f"執行發生未預期錯誤：{e}")
    finally:
        try:
            if browser:
                browser.close()
        except Exception:
            pass


if __name__ == "__main__":
    run_thsr_booking()
