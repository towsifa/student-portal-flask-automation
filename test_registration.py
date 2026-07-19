import time
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

# TEST DATA CONFIGURATION (Use a completely unique ID & Email)

NEW_STUDENT_ID = "253-33-33"
STUDENT_NAME = "MD Rayhan Mahmud"
STUDENT_EMAIL = "rayhan@gmail.com"
PASSWORD = "123456"
DEPARTMENT = "Computer Science & Engineering"
SEMESTER = "Summer 2026"

@pytest.fixture
def driver():
    # Setup chrome window parameters
    driver = webdriver.Chrome()
    driver.implicitly_wait(15)
    driver.maximize_window()
    yield driver
    driver.quit()


def test_student_registration_flow(driver):
    # Step 1: Open registration endpoint
    driver.get("http://127.0.0.1:5000/register")
    time.sleep(1)

    # Step 2: Extract HTML form nodes via IDs
    id_input = driver.find_element(By.ID, "student_id")
    name_input = driver.find_element(By.ID, "name")
    email_input = driver.find_element(By.ID, "email")
    password_input = driver.find_element(By.ID, "password")

    dept_dropdown = Select(driver.find_element(By.ID, "department"))
    sem_dropdown = Select(driver.find_element(By.ID, "semester"))

    submit_button = driver.find_element(By.ID, "register-submit")

    # Step 3: Populate user parameters into elements
    id_input.send_keys(NEW_STUDENT_ID)
    name_input.send_keys(STUDENT_NAME)
    email_input.send_keys(STUDENT_EMAIL)
    password_input.send_keys(PASSWORD)

    dept_dropdown.select_by_visible_text(DEPARTMENT)
    sem_dropdown.select_by_visible_text(SEMESTER)

    # SCREENSHOT 1: Form Filled State
    # Pausing for 10 seconds so you can comfortably take the 1st screenshot
    print("\n[INFO] Form filled. Waiting 15 seconds for SCREENSHOT 1...")
    time.sleep(15)

    # Step 4: Fire submit action trigger
    submit_button.click()

    # SCREENSHOT 2: Redirect State / Login View
    # Pausing for 10 seconds right after clicking so you can take the 2nd screenshot
    print("[INFO] Submission button clicked. Waiting 15 seconds for SCREENSHOT 2...")
    time.sleep(15)

    # Step 5: Assert execution state boundaries
    current_source = driver.page_source.lower()
    current_url = driver.current_url.lower()

    is_ok = "login" in current_url or "sign in" in current_source or "success" in current_source
    assert is_ok, "Automation was unable to capture successful registration redirection state."

    print("\n==================================================================")
    print("[SUCCESS] REGISTRATION AUTOMATION FLOW EXECUTED AND PASSED VERIFICATION!")
    print("==================================================================")

    # Terminal hold mechanism for capture stability
    input("\nVerification complete! Press Enter in the terminal to release the driver session...")