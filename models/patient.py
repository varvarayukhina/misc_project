from database import db

class Patient(db.Model):
    __tablename__ = 'patients'

    id = db.Column(db.Integer, primary_key=True)
    patient_code = db.Column(db.String(20), unique=True, nullable=False)
    sex = db.Column(db.String(10), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    diagnosis = db.Column(db.String(100), default='MIS-C')
    covid_history = db.Column(db.String(3), default='yes')
    days_after_covid = db.Column(db.Integer)

    hospitalizations = db.relationship('Hospitalization', backref='patient', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Patient {self.patient_code}>'
