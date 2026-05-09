from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

db = sqlite3.connect(
    "hospital_management_system.db",
    check_same_thread=False
)

cursor = db.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS patients (
    patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    gender TEXT,
    phone TEXT,
    disease TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS doctors (
    doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    specialization TEXT,
    phone TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS appointments (
    appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    doctor_id INTEGER,
    appointment_date TEXT,
    appointment_time TEXT,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id)
)
""")

db.commit()

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/add_patient", methods=["GET", "POST"])
def add_patient():

    if request.method == "POST":

        name = request.form["name"]
        age = request.form["age"]
        gender = request.form["gender"]
        phone = request.form["phone"]
        disease = request.form["disease"]

        sql = "INSERT INTO patients (name, age, gender, phone, disease) VALUES (%s, %s, %s, %s, %s)"
        values = (name, age, gender, phone, disease)

        cursor.execute(sql, values)
        db.commit()

        return redirect("/view_patients")

    return render_template("add_patient.html")

@app.route("/view_patients")
def view_patients():

    cursor.execute("SELECT * FROM patients")
    patients = cursor.fetchall()

    return render_template("view_patients.html", patients=patients)

@app.route("/add_doctor", methods=["GET", "POST"])
def add_doctor():

    if request.method == "POST":

        name = request.form["name"]
        specialization = request.form["specialization"]
        phone = request.form["phone"]

        sql = "INSERT INTO doctors (name, specialization, phone) VALUES (%s, %s, %s)"
        values = (name, specialization, phone)

        cursor.execute(sql, values)
        db.commit()

        return redirect("/view_doctors")

    return render_template("add_doctor.html")

@app.route("/view_doctors")
def view_doctors():

    cursor.execute("SELECT * FROM doctors")
    doctors = cursor.fetchall()

    return render_template("view_doctors.html", doctors=doctors)

@app.route("/schedule_appointment", methods=["GET", "POST"])
def schedule_appointment():

    cursor.execute("SELECT * FROM patients")
    patients = cursor.fetchall()

    cursor.execute("SELECT * FROM doctors")
    doctors = cursor.fetchall()

    if request.method == "POST":

        patient_id = request.form["patient_id"]
        doctor_id = request.form["doctor_id"]
        appointment_date = request.form["appointment_date"]
        appointment_time = request.form["appointment_time"]

        sql = """
        INSERT INTO appointments
        (patient_id, doctor_id, appointment_date, appointment_time)
        VALUES (%s, %s, %s, %s)
        """

        values = (
            patient_id,
            doctor_id,
            appointment_date,
            appointment_time
        )

        cursor.execute(sql, values)
        db.commit()

        return redirect("/appointment_records")

    return render_template(
        "schedule_appointment.html",
        patients=patients,
        doctors=doctors
    )


@app.route("/appointment_records")
def appointment_records():

    sql = """
    SELECT
        appointments.appointment_id,
        patients.name,
        doctors.name,
        doctors.specialization,
        appointments.appointment_date,
        appointments.appointment_time

    FROM appointments

    JOIN patients
    ON appointments.patient_id = patients.patient_id

    JOIN doctors
    ON appointments.doctor_id = doctors.doctor_id
    """

    cursor.execute(sql)

    appointments = cursor.fetchall()

    return render_template(
        "appointment_records.html",
        appointments=appointments
    )
if __name__ == "__main__":
    app.run(debug=True)
