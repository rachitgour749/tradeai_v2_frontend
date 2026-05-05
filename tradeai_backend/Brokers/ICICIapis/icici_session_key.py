from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import parse_qs, urlparse
import time
import pyotp

def session_automate1(url, username, password, totp):
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    driver = webdriver.Chrome(options=chrome_options)
    print(driver)
    try:
        driver.get(url)

        userid_fields = driver.find_element("xpath", "//input[@id = 'txtuid']")
        userid_fields.send_keys(username)

        pass_fields = driver.find_element("xpath", "//input[@id = 'txtPass']")
        pass_fields.send_keys(password)

        tc_checkbox = driver.find_element("xpath", "//input[@id = 'chkssTnc']")
        tc_checkbox.click()

        submit_btn = driver.find_element("xpath", "//input[@id = 'btnSubmit']")
        submit_btn.click()

        otp_input_fields = WebDriverWait(driver, 15).until(
            EC.visibility_of_any_elements_located((By.XPATH, "//input[@tg-nm='otp']"))
        )

        otp_code = pyotp.TOTP(totp).now()
        for i, digit in enumerate(otp_code):
            otp_input_fields[i].send_keys(digit)

        submit_button = driver.find_element(By.ID, "Button1")
        submit_button.click()

        WebDriverWait(driver, 2).until(EC.url_changes(driver.current_url))

        redirected_page_url = driver.current_url
        apisession = parse_qs(urlparse(redirected_page_url).query).get('apisession', [None])[0]
        return int(apisession)

    except Exception as e:
        print(e)
        return None

    finally:
        driver.quit()