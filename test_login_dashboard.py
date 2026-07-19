import time
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By

# =========================================================
# TEST DATA CONFIGURATION (Matches your exact screen metrics)
# =========================================================
EXISTING_STUDENT_ID = "253-33-33"  # Matches your actual ID in screenshot
PASSWORD = "123456"
EXPECTED_NAME = "MD Rayhan Mahmud"


# =========================================================

@pytest.fixture
def driver():
    driver = webdriver.Chrome()
    driver.implicitly_wait(15)
    driver.maximize_window()
    yield driver
    driver.quit()


def test_student_login_and_dashboard_verification(driver):
    # Step 1: Open the student portal login page direct url
    driver.get("http://127.0.0.1:5000/login")
    time.sleep(2)

    # Step 2: Locate login form nodes
    id_field = driver.find_element(By.ID, "student_id")
    pass_field = driver.find_element(By.ID, "password")
    submit_button = driver.find_element(By.ID, "login-submit")

    # Step 3: Populate user authentication properties
    id_field.send_keys(EXISTING_STUDENT_ID)
    pass_field.send_keys(PASSWORD)

    # SCREENSHOT 1: Login Form Filled State
    # Pausing for 15 seconds so you can comfortably take the 1st screenshot
    print("\n[INFO] Login fields filled. Waiting 15 seconds for SCREENSHOT 1...")
    time.sleep(15)

    # Step 4: Click login submission button
    submit_button.click()

    # SCREENSHOT 2: Dashboard View after login success
    # Pausing for 15 seconds so you can take a screenshot of the dashboard page
    print("[INFO] Clicked login. Waiting 15 seconds for SCREENSHOT 2...")
    time.sleep(15)

    # Step 5: Assert General Welcome Card & Identity Context
    welcome_header = driver.find_element(By.ID, "welcome-message")
    assert welcome_header.is_displayed(), "Dashboard welcome card container missing."
    assert EXPECTED_NAME in welcome_header.text, f"Expected user profile name '{EXPECTED_NAME}' not found."

    print("\n[SUCCESS] Phase 1: User Identity and Portal Access Validated.")

    # Step 6: Assert Academic Summary Cards Validation
    cgpa_box = driver.find_element(By.ID, "cgpa-card")
    cgpa_metric = driver.find_element(By.ID, "cgpa-value")

    assert cgpa_box.is_displayed(), "Academic summary box grid missing from dashboard view."
    print(f"[SUCCESS] Phase 2: CGPA Metrics Verified. Current Metric Value: {cgpa_metric.text}")

    print("\n==================================================================")
    print("[SUCCESS] LOGIN & DASHBOARD DATA VERIFICATION WORKFLOW PASSED!")
    print("==================================================================")

    # Terminal thread pause for capture verification
    input("\nVerification complete! Press Enter in the terminal to close browser...")