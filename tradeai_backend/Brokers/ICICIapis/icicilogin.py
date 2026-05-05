import re
import traceback
from urllib.parse import quote_plus

from selenium import webdriver
from selenium.common.exceptions import UnexpectedAlertPresentException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait


class OTP:
    def __init__(self, apikey, phone_number, password, client_id, force=False):
        self.traceback_count = 1
        self.chrome_options = Options()
        self.chrome_options.add_argument("--headless")
        self.time_to_regenrate_otp = 0
        self.apikey = apikey
        self.phone_number = phone_number
        self.password = password
        self.client_id = client_id
        self.force = force
    def __enter_otp(self, driver):
        try:
            otp_input = input(f"Enter OTP for {self.client_id}: ")
            otp_element = driver.find_element("xpath", "//input[@tg-nm='otp']")
            otp_element.send_keys(otp_input)
            driver.find_element("id", "Button1").click()
            wait = WebDriverWait(driver, 10)
            wait.until(ec.url_contains("apisession"))
            sessionid = driver.current_url.split('apisession=')[1]
            return sessionid
        except UnexpectedAlertPresentException as e:
            data_between_braces = re.findall(r'\{(.*?)\}', e.msg)
            for data in data_between_braces:
                print(data.strip())
            self.traceback_count += 1

    def __retries(self, driver):
        self.time_to_regenrate_otp = 32
        sessionid = self.__enter_otp(driver)
        return sessionid

    def get_otp_icici(self):

        driver = webdriver.Chrome(options=self.chrome_options)
        url = "https://api.icicidirect.com/apiuser/login?api_key=" + quote_plus(self.apikey)
        trials = 5
        while trials > 0:
            sessionid = self.__get_otp_icici(driver, url)
            trials -= 1
            if sessionid is None:
                if "y" != input("OTP not received. Press y to try again or any other key to exit: ").lower():
                    break
            elif sessionid == "Invalid Credentials":
                print(sessionid)
                break
            elif sessionid.isnumeric():
                # self.s.set(apikey, sessionid)
                return sessionid
        return ''

    def __get_otp_icici(self, driver, url):
        try:
            print(self.phone_number)
            driver.get(url)
            driver.find_element("id", "txtuid").send_keys(self.phone_number)
            driver.find_element("id", "txtPass").send_keys(self.password)
            driver.find_element("id", "chkssTnc").click()
            driver.find_element("id", "btnSubmit").click()
            if WebDriverWait(driver, 3).until_not(ec.alert_is_present()):
                alert = driver.switch_to.alert
                if "Invalid Credentials" in alert.text:
                    alert.accept()
                    return "Invalid Credentials"
            return self.__retries(driver)

        except Exception as e:
            print(traceback.format_exc())
            driver.quit()


