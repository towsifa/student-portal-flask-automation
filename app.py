from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps
import database
import sqlite3
import os
import random
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import webbrowser

app = Flask(__name__)
app.secret_key = 'super_secret_key_for_student_portal'

# File Upload Configuration
UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024  # 2MB max-size

# Ensure directory exists on startup
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize the database on startup
database.init_db()


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'student_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)

    return decorated_function


@app.route('/')
def index():
    if 'student_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'student_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        student_id = request.form.get('student_id', '').strip()
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        department = request.form.get('department', '').strip()
        semester = request.form.get('semester', '').strip()

        # Validation checks
        if not student_id or not name or not email or not password or not department or not semester:
            flash('All fields are required.', 'error')
            return render_template('register.html')

        hashed_password = generate_password_hash(password)

        conn = database.get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO students (student_id, name, email, password, department, semester, profile_pic)
                VALUES (?, ?, ?, ?, ?, ?, NULL)
            ''', (student_id, name, email, hashed_password, department, semester))
            conn.commit()

            # Auto-enroll in CS101 for starting out
            cursor.execute('''
                INSERT OR IGNORE INTO enrollments (student_id, course_code, grade, gpa)
                VALUES (?, ?, ?, ?)
            ''', (student_id, 'CS101', 'A', 4.0))
            conn.commit()

            flash('Registration successful! You have been logged in automatically.', 'success')
            session['student_id'] = student_id
            session['student_name'] = name
            session['profile_pic'] = None
            return redirect(url_for('dashboard'))

        except sqlite3.IntegrityError as e:
            if 'email' in str(e):
                flash('Email address is already registered.', 'error')
            else:
                flash('Student ID is already registered.', 'error')
        finally:
            conn.close()

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'student_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        student_id = request.form.get('student_id', '').strip()
        password = request.form.get('password', '').strip()

        if not student_id or not password:
            flash('Please enter both Student ID and Password.', 'error')
            return render_template('login.html')

        conn = database.get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM students WHERE student_id = ?', (student_id,))
        student = cursor.fetchone()
        conn.close()

        if student and check_password_hash(student['password'], password):
            session['student_id'] = student['student_id']
            session['student_name'] = student['name']
            session['profile_pic'] = student['profile_pic']

            # --- মডিফাইড অংশ: পাসওয়ার্ড আপডেট হয়ে থাকলে বিশেষ মেসেজ দেখাবে ---
            if session.pop('password_updated', None):
                flash('Password updated successfully!', 'success')
            else:
                flash('Login Successful! Welcome back.', 'success')

            return redirect(url_for('dashboard'))
        else:
            flash('Invalid Credentials. Please try again.', 'error')

    return render_template('login.html')


@app.route('/dashboard')
@login_required
def dashboard():
    student_id = session['student_id']

    conn = database.get_db_connection()
    cursor = conn.cursor()

    # Get student info
    cursor.execute('SELECT * FROM students WHERE student_id = ?', (student_id,))
    student = cursor.fetchone()

    # Get courses enrolled and grades
    cursor.execute('''
        SELECT e.course_code, c.course_name, c.credits, e.grade, e.gpa, e.semester 
        FROM enrollments e
        JOIN courses c ON e.course_code = c.course_code
        WHERE e.student_id = ?
    ''', (student_id,))
    enrollments = cursor.fetchall()

    # Get all notices
    cursor.execute('SELECT * FROM notices ORDER BY date DESC, id DESC')
    notices = cursor.fetchall()

    # Get list of eligible courses student is NOT enrolled in yet
    cursor.execute('''
        SELECT * FROM courses 
        WHERE course_code NOT IN (
            SELECT course_code FROM enrollments WHERE student_id = ?
        )
    ''', (student_id,))
    available_courses = cursor.fetchall()

    conn.close()

    # Calculate cumulative GPA
    total_gpa_points = 0.0
    total_credits = 0
    for row in enrollments:
        total_gpa_points += row['gpa'] * row['credits']
        total_credits += row['credits']

    cgpa = round(total_gpa_points / total_credits, 2) if total_credits > 0 else 0.0

    # Calculate semester-wise GPA for visualization
    semester_data = {}
    for row in enrollments:
        sem = row['semester']
        if sem not in semester_data:
            semester_data[sem] = {'total_points': 0.0, 'total_credits': 0}
        semester_data[sem]['total_points'] += row['gpa'] * row['credits']
        semester_data[sem]['total_credits'] += row['credits']

    def semester_sort_key(sem_str):
        try:
            season, year = sem_str.split()
            season_order = {'Spring': 1, 'Summer': 2, 'Fall': 3}
            return (int(year), season_order.get(season, 0))
        except Exception:
            return (0, 0)

    sorted_semesters = sorted(semester_data.keys(), key=semester_sort_key)
    semester_gpas = []
    for sem in sorted_semesters:
        data = semester_data[sem]
        gpa = round(data['total_points'] / data['total_credits'], 2) if data['total_credits'] > 0 else 0.0
        semester_gpas.append({
            'semester': sem,
            'gpa': gpa
        })

    return render_template(
        'dashboard.html',
        student=student,
        enrollments=enrollments,
        cgpa=cgpa,
        notices=notices,
        available_courses=available_courses,
        semester_gpas=semester_gpas
    )


@app.route('/enroll-course', methods=['POST'])
@login_required
def enroll_course():
    student_id = session['student_id']
    course_code = request.form.get('course_code', '').strip()

    if not course_code:
        flash('Please select a course to enroll.', 'error')
        return redirect(url_for('dashboard'))

    conn = database.get_db_connection()
    cursor = conn.cursor()

    # Double check if course exists and student is not enrolled
    cursor.execute('SELECT * FROM courses WHERE course_code = ?', (course_code,))
    course = cursor.fetchone()

    if not course:
        conn.close()
        flash('Invalid course code selected.', 'error')
        return redirect(url_for('dashboard'))

    cursor.execute('SELECT * FROM enrollments WHERE student_id = ? AND course_code = ?', (student_id, course_code))
    already_enrolled = cursor.fetchone()

    if already_enrolled:
        conn.close()
        flash('You are already enrolled in this course.', 'error')
        return redirect(url_for('dashboard'))

    # Fetch student's current semester
    cursor.execute('SELECT semester FROM students WHERE student_id = ?', (student_id,))
    student_row = cursor.fetchone()
    semester = student_row['semester'] if student_row else 'Fall 2026'

    # Generate mock result
    mock_grades = [
        ("A", 4.0),
        ("A-", 3.7),
        ("B+", 3.3),
        ("B", 3.0),
        ("B-", 2.7),
        ("C+", 2.3),
        ("C", 2.0)
    ]
    grade, gpa = random.choice(mock_grades)

    cursor.execute('''
        INSERT INTO enrollments (student_id, course_code, grade, gpa, semester)
        VALUES (?, ?, ?, ?, ?)
    ''', (student_id, course_code, grade, gpa, semester))
    conn.commit()
    conn.close()

    flash(f'Successfully enrolled in {course_code}! Mock grade assigned: {grade}.', 'success')
    return redirect(url_for('dashboard'))


@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    student_id = session['student_id']
    conn = database.get_db_connection()
    cursor = conn.cursor()

    if request.method == 'POST':
        # Handle regular profile information update
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        department = request.form.get('department', '').strip()
        semester = request.form.get('semester', '').strip()

        if not name or not email or not department or not semester:
            flash('All profile fields are required.', 'error')
        else:
            try:
                cursor.execute('''
                    UPDATE students 
                    SET name = ?, email = ?, department = ?, semester = ?
                    WHERE student_id = ?
                ''', (name, email, department, semester, student_id))
                conn.commit()
                session['student_name'] = name
                flash('Profile details updated successfully!', 'success')
            except sqlite3.IntegrityError:
                flash('Email is already in use by another student.', 'error')

    cursor.execute('SELECT * FROM students WHERE student_id = ?', (student_id,))
    student = cursor.fetchone()
    conn.close()

    return render_template('profile.html', student=student)


@app.route('/upload-profile-pic', methods=['POST'])
@login_required
def upload_profile_pic():
    student_id = session['student_id']

    if 'profile_pic_file' not in request.files:
        flash('No file part selected.', 'error')
        return redirect(url_for('profile'))

    file = request.files['profile_pic_file']
    if file.filename == '':
        flash('No file selected for upload.', 'error')
        return redirect(url_for('profile'))

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Unique name scheme: avatar_<student_id>.<ext>
        extension = filename.rsplit('.', 1)[1].lower()
        new_filename = f"avatar_{student_id}.{extension}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], new_filename)

        file.save(file_path)

        conn = database.get_db_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE students SET profile_pic = ? WHERE student_id = ?', (new_filename, student_id))
        conn.commit()
        conn.close()

        flash('Profile picture uploaded successfully!', 'success')
        session['profile_pic'] = new_filename
    else:
        flash('Invalid file format. Allowed formats: PNG, JPG, JPEG, GIF.', 'error')

    return redirect(url_for('profile'))


@app.route('/change-password', methods=['POST'])
@login_required
def change_password():
    student_id = session['student_id']
    current_password = request.form.get('current_password', '').strip()
    new_password = request.form.get('new_password', '').strip()
    confirm_password = request.form.get('confirm_password', '').strip()

    if not current_password or not new_password or not confirm_password:
        flash('All password fields are required.', 'error')
        return redirect(url_for('profile'))

    if new_password != confirm_password:
        flash('New passwords do not match.', 'error')
        return redirect(url_for('profile'))

    conn = database.get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT password FROM students WHERE student_id = ?', (student_id,))
    row = cursor.fetchone()

    if row and check_password_hash(row['password'], current_password):
        hashed_new_password = generate_password_hash(new_password)
        cursor.execute('UPDATE students SET password = ? WHERE student_id = ?', (hashed_new_password, student_id))
        conn.commit()

        # --- মডিফাইড অংশ: সেশন ক্লিয়ার করার আগে ফ্ল্যাগ সেট করে দিচ্ছি ---
        session.clear()
        session['password_updated'] = True
        conn.close()
        return redirect(url_for('login'))
    else:
        flash('Invalid current password. Verification failed.', 'error')
        conn.close()
        return redirect(url_for('profile'))


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('login'))


if __name__ == '__main__':
    webbrowser.open_new("http://127.0.0.1:5000")
    app.run(debug=True, port=5000)