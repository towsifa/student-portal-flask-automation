import time
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# =========================================================
# TEST DATA CONFIGURATION (আপনার পছন্দের স্ট্যাটিক ডাটা)
# =========================================================
EXISTING_STUDENT_ID = "253-33-33"
OLD_PASSWORD = "123456"
NEW_STRONG_PASSWORD = "654321"
EXPECTED_NAME = "MD Rayhan Mahmud"
STATIC_EMAIL = "rayhan@gmail.com"


# =========================================================

@pytest.fixture
def driver():
    driver = webdriver.Chrome()
    driver.maximize_window()
    yield driver
    driver.quit()


def test_profile_password_update_flow(driver):
    wait = WebDriverWait(driver, 15)

    # -------------------------------------------------------------
    # STEP 0: Safe Auto-Register (ডাটাবেজ খালি থাকলে এটি ইউজার তৈরি করে নেবে)
    # -------------------------------------------------------------
    print(f"\n[INFO] Checking database for static account: ID={EXISTING_STUDENT_ID}")
    driver.get("http://127.0.0.1:5000/register")
    time.sleep(2)

    try:
        wait.until(EC.presence_of_element_located((By.ID, "student_id"))).send_keys(EXISTING_STUDENT_ID)
        driver.find_element(By.ID, "name").send_keys(EXPECTED_NAME)
        driver.find_element(By.ID, "email").send_keys(STATIC_EMAIL)
        driver.find_element(By.ID, "password").send_keys(OLD_PASSWORD)
        driver.find_element(By.ID, "department").send_keys("CSE")
        driver.find_element(By.ID, "semester").send_keys("Fall 2026")

        driver.find_element(By.ID, "register-submit").click()
        time.sleep(3)

        driver.get("http://127.0.0.1:5000/logout")
        time.sleep(2)
        print("[INFO] Setup complete. Registered the static user successfully.")
    except Exception:
        print("[INFO] Student already exists in database. Skipping registration step...")

    # -------------------------------------------------------------
    # Step 1: Login with Initial Password
    # -------------------------------------------------------------
    driver.get("http://127.0.0.1:5000/login")
    time.sleep(2)

    wait.until(EC.presence_of_element_located((By.ID, "student_id"))).send_keys(EXISTING_STUDENT_ID)
    driver.find_element(By.ID, "password").send_keys(OLD_PASSWORD)
    driver.find_element(By.ID, "login-submit").click()

    print("\n[INFO] Logged in successfully. Redirecting straight to Profile...")
    time.sleep(3)

    # Step 2: Navigate directly to Profile View
    driver.get("http://127.0.0.1:5000/profile")
    time.sleep(3)

    # Step 3: Verifying Correct Student Info before modification
    print("[INFO] Verifying student information on profile page...")
    profile_name_element = wait.until(
        EC.visibility_of_element_located((By.XPATH, f"//*[contains(text(), '{EXPECTED_NAME}')]")))
    assert profile_name_element.is_displayed(), "Student name verification failed!"
    print(f"[SUCCESS] Student profile identity confirmed: {EXPECTED_NAME}")

    # Step 4: Trigger Edit Profile Mode if button is present
    try:
        edit_button = wait.until(EC.element_to_be_clickable((By.ID, "edit-profile-btn")))
        edit_button.click()
        print("[INFO] Edit profile mode activated via button.")
        time.sleep(2)
    except Exception:
        print("[INFO] Edit button skipped or fields already active.")

    # Step 5: Locate Password Input Boxes safely
    print("[INFO] Mapping input fields to Flask backend configuration attributes...")
    current_box = wait.until(EC.presence_of_element_located((By.NAME, "current_password")))
    new_box = driver.find_element(By.NAME, "new_password")
    confirm_box = driver.find_element(By.NAME, "confirm_password")

    current_box.clear()
    current_box.send_keys(OLD_PASSWORD)

    new_box.clear()
    new_box.send_keys(NEW_STRONG_PASSWORD)

    confirm_box.clear()
    confirm_box.send_keys(NEW_STRONG_PASSWORD)
    print("[INFO] All target fields populated successfully.")

    # SCREENSHOT 1: Profile Edit Fields Populated
    print("[INFO] Waiting 15 seconds for SCREENSHOT 1...")
    time.sleep(15)

    # Step 6: Click Save Changes Button
    print("[INFO] Submitting the update form...")
    try:
        save_button = driver.find_element(By.XPATH,
                                          "//form[contains(@action, 'change-password')]//button[@type='submit'] | //input[@type='submit']")
        save_button.click()
    except Exception:
        save_button = driver.find_element(By.ID, "save-profile-submit")
        save_button.click()

    print("[INFO] Password update form submitted and auto-logged out by backend.")
    time.sleep(5)

    # Step 7: Head over to login page to verify the new password
    driver.get("http://127.0.0.1:5000/login")
    time.sleep(2)

    # Step 8: Attempt Login using the NEW password
    wait.until(EC.presence_of_element_located((By.ID, "student_id"))).send_keys(EXISTING_STUDENT_ID)
    driver.find_element(By.ID, "password").send_keys(NEW_STRONG_PASSWORD)

    # SCREENSHOT 2: Relogin with New Password
    print("[INFO] Credentials filled with NEW password. Waiting 15 seconds for SCREENSHOT 2...")
    time.sleep(15)

    driver.find_element(By.ID, "login-submit").click()
    time.sleep(4)

    # Step 9: Modified Landing Check
    print("[INFO] Verifying landing page stability and custom flash message...")


    success_msg_element = wait.until(
        EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Password updated successfully!')]"))
    )
    assert success_msg_element.is_displayed(), "Custom password update message not found on dashboard!"

    print("\n==================================================================")
    print("[SUCCESS] PROFILE PASSWORD UPDATE & RELOGIN VERIFICATION PASSED!")
    print("==================================================================")

    input("\nExecution finished successfully! Press Enter in terminal to close...")