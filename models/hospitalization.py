from database import db

class Hospitalization(db.Model):
    __tablename__ = 'hospitalizations'

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    admission_date = db.Column(db.String(20), nullable=False)
    discharge_date = db.Column(db.String(20))
    severity = db.Column(db.String(20))       # mild / moderate / severe
    icu_required = db.Column(db.String(3))    # yes / no
    fever = db.Column(db.String(3))           # yes / no
    outcome = db.Column(db.String(30))        # recovered / complications

    lab_results = db.relationship('LabResult', backref='hospitalization', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Hospitalization {self.id} for Patient {self.patient_id}>'
