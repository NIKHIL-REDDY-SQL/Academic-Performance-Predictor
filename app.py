from flask import Flask, render_template, request, redirect, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "academic123"

# ================= DATABASE =================

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="MYSQL2006",
    database="academic_predictor"
)

cursor = db.cursor(buffered=True)
# ================= FUNCTIONS =================

def attendance_marks(att):

    if att < 75:
        return 0
    elif att <= 80:
        return 3
    elif att <= 90:
        return 4
    else:
        return 5


def eligibility(att):

    if att < 75:
        return "Not Eligible"

    return "Eligible"

def calculate_internal(t1, t2, t3, assignment, attendance):

    avg_test = (t1 + t2 + t3) / 3

    internal = avg_test + assignment + attendance_marks(attendance)

    return round(internal, 2)


def risk_level(internal):

    if internal < 20:
        return "High Risk"

    elif internal < 30:
        return "Medium Risk"

    else:
        return "Low Risk"

# ================= HOME =================

@app.route('/')
def home():
    return render_template('index.html')

# ================= STUDENT LOGIN =================

@app.route('/student-login', methods=['GET', 'POST'])
def student_login():

    if request.method == 'POST':

        session['student'] = request.form['reg_no']

        return redirect('/student-dashboard')

    return render_template('student_login.html')

# ================= FACULTY LOGIN =================

@app.route('/faculty-login', methods=['GET', 'POST'])
def faculty_login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        cursor.execute(
            "SELECT * FROM faculty WHERE username=%s AND password=%s",
            (username, password)
        )

        faculty = cursor.fetchone()

        if faculty:
            session['faculty'] = username
            return redirect('/faculty-dashboard')

        return "Invalid Faculty Login"

    return render_template('faculty_login.html')

# ================= STUDENT DASHBOARD =================

@app.route('/student-dashboard')
def student_dashboard():

    if 'student' not in session:
        return redirect('/student-login')

    return render_template('student_dashboard.html')

# ================= CALCULATE =================

@app.route('/calculate', methods=['POST'])
def calculate():

    name = request.form['name']
    reg_no = request.form['reg_no']
    cgpa = request.form['cgpa']

    # ================= VALIDATION =================

    if float(request.form['s1_t1']) > 30:
        return "Subject 1 Test 1 cannot exceed 30"

    if float(request.form['s1_t2']) > 30:
        return "Subject 1 Test 2 cannot exceed 30"

    if float(request.form['s1_t3']) > 30:
        return "Subject 1 Test 3 cannot exceed 30"

    if float(request.form['s1_assign']) > 5:
        return "Subject 1 Assignment cannot exceed 5"

    if float(request.form['s1_att']) > 100:
        return "Attendance cannot exceed 100"

    # ================= ATTENDANCE =================

    s1_att_marks = attendance_marks(float(request.form['s1_att']))
    s2_att_marks = attendance_marks(float(request.form['s2_att']))
    s3_att_marks = attendance_marks(float(request.form['s3_att']))
    s4_att_marks = attendance_marks(float(request.form['s4_att']))

    # ================= ELIGIBILITY =================

    s1_status = eligibility(float(request.form['s1_att']))
    s2_status = eligibility(float(request.form['s2_att']))
    s3_status = eligibility(float(request.form['s3_att']))
    s4_status = eligibility(float(request.form['s4_att']))

    # ================= SUBJECT 1 =================

    sub1 = calculate_internal(
        float(request.form['s1_t1']),
        float(request.form['s1_t2']),
        float(request.form['s1_t3']),
        float(request.form['s1_assign']),
        float(request.form['s1_att'])
    )

    risk1 = risk_level(sub1)

    # ================= SUBJECT 2 =================

    sub2 = calculate_internal(
        float(request.form['s2_t1']),
        float(request.form['s2_t2']),
        float(request.form['s2_t3']),
        float(request.form['s2_assign']),
        float(request.form['s2_att'])
    )

    risk2 = risk_level(sub2)

    # ================= SUBJECT 3 =================

    sub3 = calculate_internal(
        float(request.form['s3_t1']),
        float(request.form['s3_t2']),
        float(request.form['s3_t3']),
        float(request.form['s3_assign']),
        float(request.form['s3_att'])
    )

    risk3 = risk_level(sub3)

    # ================= SUBJECT 4 =================

    sub4 = calculate_internal(
        float(request.form['s4_t1']),
        float(request.form['s4_t2']),
        float(request.form['s4_t3']),
        float(request.form['s4_assign']),
        float(request.form['s4_att'])
    )

    risk4 = risk_level(sub4)

    # ================= OVERALL RISK =================

    overall_internal = (sub1 + sub2 + sub3 + sub4) / 4
    overall_risk = risk_level(overall_internal)

    # ================= CHECK EXISTING STUDENT =================

    cursor.execute(
        "SELECT * FROM students WHERE reg_no=%s",
        (reg_no,)
    )

    existing_student = cursor.fetchone()

    # ================= UPDATE =================

    if existing_student:

        sql = """
        UPDATE students
        SET
            name=%s,
            cgpa=%s,
            sub1_internal=%s,
            sub1_risk=%s,
            sub2_internal=%s,
            sub2_risk=%s,
            sub3_internal=%s,
            sub3_risk=%s,
            sub4_internal=%s,
            sub4_risk=%s
        WHERE reg_no=%s
        """

        values = (
            name,
            cgpa,
            sub1, risk1,
            sub2, risk2,
            sub3, risk3,
            sub4, risk4,
            reg_no
        )

        cursor.execute(sql, values)

    # ================= INSERT =================

    else:

        sql = """
        INSERT INTO students(
            name,
            reg_no,
            cgpa,
            sub1_internal,
            sub1_risk,
            sub2_internal,
            sub2_risk,
            sub3_internal,
            sub3_risk,
            sub4_internal,
            sub4_risk
        )
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """

        values = (
            name,
            reg_no,
            cgpa,
            sub1, risk1,
            sub2, risk2,
            sub3, risk3,
            sub4, risk4
        )

        cursor.execute(sql, values)

    db.commit()

    return render_template(
        'result.html',
        name=name,
        reg_no=reg_no,
        cgpa=cgpa,

        sub1=sub1,
        risk1=risk1,

        sub2=sub2,
        risk2=risk2,

        sub3=sub3,
        risk3=risk3,

        sub4=sub4,
        risk4=risk4,

        s1_att_marks=s1_att_marks,
        s2_att_marks=s2_att_marks,
        s3_att_marks=s3_att_marks,
        s4_att_marks=s4_att_marks,

        s1_status=s1_status,
        s2_status=s2_status,
        s3_status=s3_status,
        s4_status=s4_status,

        overall_risk=overall_risk
    )
# ================= FACULTY DASHBOARD =================
@app.route('/faculty-dashboard')
def faculty_dashboard():

    if 'faculty' not in session:
        return redirect('/faculty-login')

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    total_students = len(students)

    high_risk = 0
    medium_risk = 0
    low_risk = 0

    for student in students:

        risks = [student[5], student[7], student[9], student[11]]

        for risk in risks:

            if risk == "High Risk":
                high_risk += 1

            elif risk == "Medium Risk":
                medium_risk += 1

            elif risk == "Low Risk":
                low_risk += 1

    return render_template(
        'faculty_dashboard.html',
        students=students,
        total_students=total_students,
        high_risk=high_risk,
        medium_risk=medium_risk,
        low_risk=low_risk
    )


@app.route('/search-student', methods=['POST'])
def search_student():

    if 'faculty' not in session:
        return redirect('/faculty-login')

    reg_no = request.form['reg_no']

    cursor.execute(
        "SELECT * FROM students WHERE reg_no=%s",
        (reg_no,)
    )

    students = cursor.fetchall()

    total_students = len(students)

    high_risk = 0
    medium_risk = 0
    low_risk = 0

    for student in students:

        risks = [student[5], student[7], student[9], student[11]]

        for risk in risks:

            if risk == "High Risk":
                high_risk += 1

            elif risk == "Medium Risk":
                medium_risk += 1

            elif risk == "Low Risk":
                low_risk += 1

    return render_template(
        'faculty_dashboard.html',
        students=students,
        total_students=total_students,
        high_risk=high_risk,
        medium_risk=medium_risk,
        low_risk=low_risk
    )
# ================= DELETE STUDENT =================

@app.route('/delete-student/<int:id>')
def delete_student(id):

    if 'faculty' not in session:
        return redirect('/faculty-login')

    cursor.execute(
        "DELETE FROM students WHERE id=%s",
        (id,)
    )

    db.commit()

    return redirect('/faculty-dashboard')


# ================= HIGH RISK FILTER =================

@app.route('/high-risk')
def high_risk_students():

    if 'faculty' not in session:
        return redirect('/faculty-login')

    cursor.execute("""
    SELECT * FROM students
    WHERE sub1_risk='High Risk'
       OR sub2_risk='High Risk'
       OR sub3_risk='High Risk'
       OR sub4_risk='High Risk'
    """)

    students = cursor.fetchall()

    return render_template(
        'faculty_dashboard.html',
        students=students,
        total_students=len(students),
        high_risk=len(students),
        medium_risk=0,
        low_risk=0
    )


# ================= MEDIUM RISK FILTER =================

@app.route('/medium-risk')
def medium_risk_students():

    if 'faculty' not in session:
        return redirect('/faculty-login')

    cursor.execute("""
    SELECT * FROM students
    WHERE sub1_risk='Medium Risk'
       OR sub2_risk='Medium Risk'
       OR sub3_risk='Medium Risk'
       OR sub4_risk='Medium Risk'
    """)

    students = cursor.fetchall()

    return render_template(
        'faculty_dashboard.html',
        students=students,
        total_students=len(students),
        high_risk=0,
        medium_risk=len(students),
        low_risk=0
    )


# ================= LOW RISK FILTER =================

@app.route('/low-risk')
def low_risk_students():

    if 'faculty' not in session:
        return redirect('/faculty-login')

    cursor.execute("""
    SELECT * FROM students
    WHERE sub1_risk='Low Risk'
       OR sub2_risk='Low Risk'
       OR sub3_risk='Low Risk'
       OR sub4_risk='Low Risk'
    """)

    students = cursor.fetchall()

    return render_template(
        'faculty_dashboard.html',
        students=students,
        total_students=len(students),
        high_risk=0,
        medium_risk=0,
        low_risk=len(students)
    )

# ================= LOGOUT =================

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/')

# ================= RUN =================

if __name__ == '__main__':
    app.run(debug=True)