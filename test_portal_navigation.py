import time
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# =========================================================
# TEST DATA CONFIGURATION
# =========================================================
EXISTING_STUDENT_ID = "253-33-33"
CURRENT_PASSWORD = "123456"
EXPECTED_NAME = "MD Rayhan Mahmud"


# =========================================================

@pytest.fixture
def driver():
    driver = webdriver.Chrome()
    driver.maximize_window()
    yield driver
    driver.quit()


def test_student_portal_navigation_and_verification(driver):
    wait = WebDriverWait(driver, 15)

    # Step 1: Opening the portal
    driver.get("http://127.0.0.1:5000/login")
    print("\n[INFO] Portal opened successfully.")
    time.sleep(2)

    # Step 2: Performing login
    wait.until(EC.presence_of_element_located((By.ID, "student_id"))).send_keys(EXISTING_STUDENT_ID)
    driver.find_element(By.ID, "password").send_keys(CURRENT_PASSWORD)
    driver.find_element(By.ID, "login-submit").click()
    print("[INFO] Login submitted.")

    # Step 3: Navigate to Dashboard and verify student info
    print("[INFO] Navigating to Dashboard...")
    time.sleep(3)

    dashboard_name = wait.until(
        EC.visibility_of_element_located((By.XPATH, f"//*[contains(text(), '{EXPECTED_NAME}')]")))
    assert dashboard_name.is_displayed(), "Dashboard student name verification failed!"
    print(f"[SUCCESS] Student Name '{EXPECTED_NAME}' verified on Dashboard.")

    # Step 4: Navigating to Profile Page
    driver.get("http://127.0.0.1:5000/profile")
    print("[INFO] Navigated directly to Profile page.")
    time.sleep(3)

    # Step 5: Verify student info on Profile Page
    profile_name = wait.until(EC.visibility_of_element_located((By.XPATH, f"//*[contains(text(), '{EXPECTED_NAME}')]")))
    assert profile_name.is_displayed(), "Profile student name verification failed!"
    print(f"[SUCCESS] Student Name '{EXPECTED_NAME}' verified on Profile Page.")

    # Pause for report screenshot
    print("[INFO] Navigation & Verification Complete. Waiting 10 seconds for screenshot...")
    time.sleep(10)

    print("\n==================================================================")
    print("[SUCCESS] PORTAL LOGIN, NAVIGATION & INFO VERIFICATION PASSED!")
    print("==================================================================")