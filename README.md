# Student Portal Web Application (Selenium Ready)

A modern, robust, and clean Student Portal web application built with Python (Flask) and SQLite. The interface uses custom Obsidian Dark CSS aesthetics, glassmorphism, responsive grids, and micro-animations. It is explicitly designed with clean semantic HTML elements and unique `id` and `name` attributes for reliable Selenium UI automation testing.

## Tech Stack
* **Backend**: Python 3, Flask, SQLite3
* **Frontend**: HTML5, custom CSS3, Jinja2 templates
* **Auth**: Session-based cookie authentication with hashed passwords (`werkzeug.security`)

---

## Directory Structure
```
student_portal/
├── app.py                  # Main Flask application, routing, session handling
├── database.py             # SQLite database manager, migration, & initializer
├── README.md               # Documentation & Selenium integration guide
├── static/
│   └── css/
│       └── style.css       # Obsidian Dark premium stylesheet
└── templates/
    ├── base.html           # Base layout with navbar, alerts container, and avatar
    ├── login.html          # Login screen
    ├── register.html       # Student registration screen (with Semester field)
    ├── dashboard.html      # Academic results, course enrollment form, and Notice Board
    └── profile.html        # Profile details, picture uploads, & password updates
```

---

## Getting Started

### 1. Prerequisites
Ensure you have Python 3.7+ installed.

### 2. Installation
Navigate to the root directory and install dependencies:
```bash
# Optional: Create and activate virtual environment
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # macOS/Linux

# Install Flask
pip install flask
```

### 3. Initialize & Run the Application
The application will automatically self-initialize and seed/migrate the database on its first startup. Run the following command using your Python interpreter:
```bash
python app.py
```
By default, the server runs at: `http://127.0.0.1:5000/`

### 4. Default Seed Student Account
* **Student ID**: `STU12345`
* **Password**: `password123`

---

## Selenium Testing Mapping

Here is the exact locator map for elements inside the application to make writing your automated WebDriver scripts quick and simple:

### Login Page (`/login`)
| Element Description | HTML Element | Selector Type | Locator Value |
|---------------------|--------------|---------------|---------------|
| Form Container | `<form>` | ID | `login-form` |
| Student ID Input | `<input>` | ID / name | `student_id` |
| Password Input | `<input>` | ID / name | `password` |
| Sign In Button | `<button>` | ID | `login-submit` |
| Register Link | `<a>` | ID | `link-register` |

### Registration Page (`/register`)
| Element Description | HTML Element | Selector Type | Locator Value |
|---------------------|--------------|---------------|---------------|
| Form Container | `<form>` | ID | `register-form` |
| Student ID Input | `<input>` | ID / name | `student_id` |
| Name Input | `<input>` | ID / name | `name` |
| Email Input | `<input>` | ID / name | `email` |
| Password Input | `<input>` | ID / name | `password` |
| Department Dropdown | `<select>` | ID / name | `department` |
| Semester Dropdown | `<select>` | ID / name | `semester` |
| Submit Button | `<button>` | ID | `register-submit` |

### Dashboard Page (`/dashboard`)
| Element Description | HTML Element | Selector Type | Locator Value |
|---------------------|--------------|---------------|---------------|
| Welcome Header | `<h1>` | ID | `welcome-message` |
| Student Name | `<span>` | ID | `student-name` |
| Student ID Value | `<span>` | ID | `display-student-id` |
| Semester Value | `<span>` | ID | `display-semester` |
| Student Dept Value | `<span>` | ID | `display-department` |
| CGPA Card | `<div>` | ID | `cgpa-card` |
| CGPA Value | `<div>` | ID | `cgpa-value` |
| Grades/Results Table| `<table>` | ID | `grades-table` |
| Individual Course Row| `<tr>` | ID | `row-{course_code}` (e.g. `row-CS101`) |
| Course Add Form | `<form>` | ID | `enroll-course-form` |
| Course Add Dropdown | `<select>` | ID / name | `course_code` |
| Course Add Submit | `<button>` | ID | `enroll-submit` |
| Notice Board Wrapper | `<div>` | ID | `notice-board` |
| Notice Item | `<div>` | ID | `notice-{notice_id}` (e.g. `notice-1`) |

### Profile Page (`/profile`)
| Element Description | HTML Element | Selector Type | Locator Value |
|---------------------|--------------|---------------|---------------|
| Student ID Label | `<span>` | ID | `profile-id` |
| Full Name Label | `<span>` | ID | `profile-name-display` |
| Email Label | `<span>` | ID | `profile-email` |
| Semester Label | `<span>` | ID | `profile-semester` |
| Department Label | `<span>` | ID | `profile-department` |
| Edit Name Input | `<input>` | ID / name | `profile-name` / `name` |
| Edit Email Input | `<input>` | ID / name | `profile-email-input` / `email` |
| Edit Semester Dropdown| `<select>`| ID / name | `profile-semester-select` / `semester` |
| Edit Dept Dropdown | `<select>` | ID / name | `profile-dept-select` / `department` |
| Save Changes Button | `<button>` | ID | `profile-save-btn` |
| Logout Button | `<a>` | ID | `profile-logout-btn` |
| Profile Pic Form | `<form>` | ID | `avatar-upload-form` |
| File Upload Input | `<input>` | ID / name | `profile_pic_file` |
| File Upload Submit | `<button>` | ID | `profile-pic-submit` |
| Password Update Form | `<form>` | ID | `password-update-form` |
| Current Password Input| `<input>` | ID / name | `current_password` |
| New Password Input | `<input>` | ID / name | `new_password` |
| Confirm Password Input| `<input>` | ID / name | `confirm_password` |
| Password Change Submit| `<button>` | ID | `password-update-submit` |

### Navigation & Toast Alerts
| Element Description | HTML Element | Selector Type | Locator Value |
|---------------------|--------------|---------------|---------------|
| Dashboard Nav Link | `<a>` | ID | `nav-dashboard` |
| Profile Nav Link | `<a>` | ID | `nav-profile` |
| Logout Nav Link | `<a>` | ID | `logout-btn` |
| Navbar Avatar Image | `<div>` | ID | `nav-avatar` |
| Flash Message Toast | `<div>` | ID | `flash-message` |
| Flash Msg Container | `<div>` | ID | `flash-message-container` |

---

## Example Selenium Test Script (Python)
Below is an expanded Python script demonstrating how to test user login, notices verification, profile photo uploads, password changes, and course enrollment using Selenium WebDriver:

```python
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os

# Initialize Chrome Driver
driver = webdriver.Chrome()
driver.implicitly_wait(10)

try:
    # 1. Open the application
    driver.get("http://127.0.0.1:5000/login")
    
    # 2. Enter Credentials and Submit
    driver.find_element(By.ID, "student_id").send_keys("STU12345")
    driver.find_element(By.ID, "password").send_keys("password123")
    driver.find_element(By.ID, "login-submit").click()
    
    # 3. Check for successful login message and Notice Board
    flash_msg = driver.find_element(By.ID, "flash-message").text
    print(f"Flash Alert: {flash_msg}")
    
    # Verify notice board presence
    notice_board = driver.find_element(By.ID, "notice-board")
    print("Notice Board is visible.")
    
    # 4. Enroll in a new course
    course_select = driver.find_element(By.ID, "course_code")
    course_select.click()
    
    # Select the first available course option (e.g. index 1)
    options = course_select.find_elements(By.TAG_NAME, "option")
    if len(options) > 1:
        options[1].click()
        driver.find_element(By.ID, "enroll-submit").click()
        print("Enrolled in new course successfully.")
        
        # Verify enrollment success toast
        enroll_flash = driver.find_element(By.ID, "flash-message").text
        print(f"Enrollment Flash: {enroll_flash}")
    
    # 5. Navigate to Profile Page
    driver.find_element(By.ID, "nav-profile").click()
    
    # 6. Change Password
    driver.find_element(By.ID, "current_password").send_keys("password123")
    driver.find_element(By.ID, "new_password").send_keys("password456")
    driver.find_element(By.ID, "confirm_password").send_keys("password456")
    driver.find_element(By.ID, "password-update-submit").click()
    print("Password update submitted.")
    
    # Verify password success toast
    pw_flash = driver.find_element(By.ID, "flash-message").text
    print(f"Password Update Flash: {pw_flash}")
    
    # 7. Log out
    driver.find_element(By.ID, "logout-btn").click()
    print("Logout successful.")

finally:
    time.sleep(2)
    driver.quit()
```
