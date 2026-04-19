from database import db

class LabResult(db.Model):
    __tablename__ = 'lab_results'

    id = db.Column(db.Integer, primary_key=True)
    hospitalization_id = db.Column(db.Integer, db.ForeignKey('hospitalizations.id'), nullable=False)
    crp = db.Column(db.Float)         # C-reactive protein, mg/L
    ferritin = db.Column(db.Float)    # ng/mL
    d_dimer = db.Column(db.Float)     # mg/L FEU
    platelets = db.Column(db.Float)   # x10^9/L
    lymphocytes = db.Column(db.Float) # x10^9/L
    leukocytes = db.Column(db.Float)  # x10^9/L
    creatinine = db.Column(db.Float)  # umol/L
    troponin = db.Column(db.Float)    # ng/mL
    test_date = db.Column(db.String(20))

    def __repr__(self):
        return f'<LabResult {self.id} for Hospitalization {self.hospitalization_id}>'
