from flask import Flask, render_template, request, redirect, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

app.config['SECRET_KEY'] = 'hospital_secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hospital.db'

db = SQLAlchemy(app)

# ================= MODELS =================

class Doctor(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    fullname = db.Column(
        db.String(200),
        nullable=False
    )

    specialist = db.Column(
        db.String(200),
        nullable=False
    )

    phone = db.Column(
        db.String(50),
        nullable=False
    )

    patients = db.relationship(
        'Patient',
        backref='doctor',
        lazy=True
    )

    def __repr__(self):
        return self.fullname

class Patient(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    fullname = db.Column(
        db.String(200),
        nullable=False
    )

    age = db.Column(
        db.Integer,
        nullable=False
    )

    disease = db.Column(
        db.String(300),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    doctor_id = db.Column(
        db.Integer,
        db.ForeignKey('doctor.id'),
        nullable=False
    )

    def __repr__(self):
        return self.fullname

# ================= ROUTES =================

@app.route('/')
def home():

    doctors = Doctor.query.all()

    return render_template(
        'home.html',
        doctors=doctors
    )

@app.route('/add-doctor', methods=['GET', 'POST'])
def add_doctor():

    if request.method == 'POST':

        fullname = request.form['fullname']
        specialist = request.form['specialist']
        phone = request.form['phone']

        doctor = Doctor(
            fullname=fullname,
            specialist=specialist,
            phone=phone
        )

        db.session.add(doctor)
        db.session.commit()

        flash("Doctor Added")

        return redirect('/')

    return render_template('add_doctor.html')

@app.route('/doctor/<int:id>')
def doctor_detail(id):

    doctor = Doctor.query.get_or_404(id)

    return render_template(
        'doctor_detail.html',
        doctor=doctor
    )

@app.route('/add-patient/<int:id>', methods=['GET', 'POST'])
def add_patient(id):

    doctor = Doctor.query.get_or_404(id)

    if request.method == 'POST':

        fullname = request.form['fullname']
        age = request.form['age']
        disease = request.form['disease']

        patient = Patient(
            fullname=fullname,
            age=age,
            disease=disease,
            doctor_id=doctor.id
        )

        db.session.add(patient)
        db.session.commit()

        return redirect(f'/doctor/{id}')

    return render_template(
        'add_patient.html',
        doctor=doctor
    )

@app.route('/delete-patient/<int:id>')
def delete_patient(id):

    patient = Patient.query.get_or_404(id)

    db.session.delete(patient)
    db.session.commit()

    return redirect('/')

# ================= MAIN =================

if __name__ == '__main__':

    with app.app_context():
        db.create_all()

    app.run(debug=True)
