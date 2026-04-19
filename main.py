from flask import Flask, render_template, request, redirect, url_for, flash
from database import db
from models.patient import Patient
from models.hospitalization import Hospitalization
from models.lab_result import LabResult
from schemas.patient import validate_patient
from schemas.hospitalization import validate_hospitalization
from schemas.lab_result import validate_lab_result

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///misc_db.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'misc-secret-key-2026'

db.init_app(app)

with app.app_context():
    db.create_all()

# ─────────────────────── ГЛАВНАЯ ───────────────────────

@app.route('/')
def index():
    total_patients = Patient.query.count()
    total_hosp = Hospitalization.query.count()
    total_labs = LabResult.query.count()
    icu_count = Hospitalization.query.filter_by(icu_required='yes').count()

    # Средние значения лабораторных показателей
    from sqlalchemy import func
    avg_crp = db.session.query(func.avg(LabResult.crp)).scalar()
    avg_ferritin = db.session.query(func.avg(LabResult.ferritin)).scalar()

    severity_counts = {
        'mild': Hospitalization.query.filter_by(severity='mild').count(),
        'moderate': Hospitalization.query.filter_by(severity='moderate').count(),
        'severe': Hospitalization.query.filter_by(severity='severe').count(),
    }

    return render_template('index.html',
        total_patients=total_patients,
        total_hosp=total_hosp,
        total_labs=total_labs,
        icu_count=icu_count,
        avg_crp=round(avg_crp, 1) if avg_crp else 0,
        avg_ferritin=round(avg_ferritin, 1) if avg_ferritin else 0,
        severity_counts=severity_counts,
    )

# ─────────────────────── ПАЦИЕНТЫ ───────────────────────

@app.route('/patients')
def patients_list():
    search = request.args.get('search', '')
    sex_filter = request.args.get('sex', '')
    query = Patient.query
    if search:
        query = query.filter(Patient.patient_code.contains(search))
    if sex_filter:
        query = query.filter_by(sex=sex_filter)
    patients = query.order_by(Patient.id).all()
    return render_template('patients_list.html', patients=patients, search=search, sex_filter=sex_filter)

@app.route('/patients/<int:patient_id>')
def patient_detail(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    return render_template('patient_detail.html', patient=patient)

@app.route('/patients/add', methods=['GET', 'POST'])
def patient_add():
    if request.method == 'POST':
        data = request.form
        errors = validate_patient(data)
        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('patient_form.html', patient=None, data=data)
        existing = Patient.query.filter_by(patient_code=data['patient_code']).first()
        if existing:
            flash('Пациент с таким кодом уже существует', 'error')
            return render_template('patient_form.html', patient=None, data=data)
        patient = Patient(
            patient_code=data['patient_code'],
            sex=data['sex'],
            age=int(data['age']),
            diagnosis=data.get('diagnosis', 'MIS-C'),
            covid_history=data.get('covid_history', 'yes'),
            days_after_covid=int(data['days_after_covid']) if data.get('days_after_covid') else None,
        )
        db.session.add(patient)
        db.session.commit()
        flash('Пациент добавлен', 'success')
        return redirect(url_for('patient_detail', patient_id=patient.id))
    return render_template('patient_form.html', patient=None, data={})

@app.route('/patients/<int:patient_id>/edit', methods=['GET', 'POST'])
def patient_edit(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    if request.method == 'POST':
        data = request.form
        errors = validate_patient(data)
        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('patient_form.html', patient=patient, data=data)
        patient.patient_code = data['patient_code']
        patient.sex = data['sex']
        patient.age = int(data['age'])
        patient.diagnosis = data.get('diagnosis', 'MIS-C')
        patient.covid_history = data.get('covid_history', 'yes')
        patient.days_after_covid = int(data['days_after_covid']) if data.get('days_after_covid') else None
        db.session.commit()
        flash('Данные обновлены', 'success')
        return redirect(url_for('patient_detail', patient_id=patient.id))
    return render_template('patient_form.html', patient=patient, data=patient.__dict__)

@app.route('/patients/<int:patient_id>/delete', methods=['POST'])
def patient_delete(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    db.session.delete(patient)
    db.session.commit()
    flash('Пациент удалён', 'success')
    return redirect(url_for('patients_list'))

# ─────────────────────── ГОСПИТАЛИЗАЦИИ ───────────────────────

@app.route('/patients/<int:patient_id>/hospitalizations/add', methods=['GET', 'POST'])
def hospitalization_add(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    if request.method == 'POST':
        data = request.form
        errors = validate_hospitalization(data)
        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('hospitalization_form.html', patient=patient, hosp=None, data=data)
        hosp = Hospitalization(
            patient_id=patient_id,
            admission_date=data['admission_date'],
            discharge_date=data.get('discharge_date') or None,
            severity=data['severity'],
            icu_required=data.get('icu_required', 'no'),
            fever=data.get('fever', 'yes'),
            outcome=data.get('outcome', 'recovered'),
        )
        db.session.add(hosp)
        db.session.commit()
        flash('Госпитализация добавлена', 'success')
        return redirect(url_for('patient_detail', patient_id=patient_id))
    return render_template('hospitalization_form.html', patient=patient, hosp=None, data={})

@app.route('/hospitalizations/<int:hosp_id>/edit', methods=['GET', 'POST'])
def hospitalization_edit(hosp_id):
    hosp = Hospitalization.query.get_or_404(hosp_id)
    if request.method == 'POST':
        data = request.form
        errors = validate_hospitalization(data)
        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('hospitalization_form.html', patient=hosp.patient, hosp=hosp, data=data)
        hosp.admission_date = data['admission_date']
        hosp.discharge_date = data.get('discharge_date') or None
        hosp.severity = data['severity']
        hosp.icu_required = data.get('icu_required', 'no')
        hosp.fever = data.get('fever', 'yes')
        hosp.outcome = data.get('outcome', 'recovered')
        db.session.commit()
        flash('Госпитализация обновлена', 'success')
        return redirect(url_for('patient_detail', patient_id=hosp.patient_id))
    return render_template('hospitalization_form.html', patient=hosp.patient, hosp=hosp, data=hosp.__dict__)

@app.route('/hospitalizations/<int:hosp_id>/delete', methods=['POST'])
def hospitalization_delete(hosp_id):
    hosp = Hospitalization.query.get_or_404(hosp_id)
    patient_id = hosp.patient_id
    db.session.delete(hosp)
    db.session.commit()
    flash('Госпитализация удалена', 'success')
    return redirect(url_for('patient_detail', patient_id=patient_id))

# ─────────────────────── ЛАБОРАТОРНЫЕ ПОКАЗАТЕЛИ ───────────────────────

@app.route('/hospitalizations/<int:hosp_id>/labs/add', methods=['GET', 'POST'])
def lab_add(hosp_id):
    hosp = Hospitalization.query.get_or_404(hosp_id)
    if request.method == 'POST':
        data = request.form
        errors = validate_lab_result(data)
        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('lab_form.html', hosp=hosp, lab=None, data=data)
        def to_float(val):
            return float(val) if val else None
        lab = LabResult(
            hospitalization_id=hosp_id,
            test_date=data.get('test_date') or None,
            crp=to_float(data.get('crp')),
            ferritin=to_float(data.get('ferritin')),
            d_dimer=to_float(data.get('d_dimer')),
            platelets=to_float(data.get('platelets')),
            lymphocytes=to_float(data.get('lymphocytes')),
            leukocytes=to_float(data.get('leukocytes')),
            creatinine=to_float(data.get('creatinine')),
            troponin=to_float(data.get('troponin')),
        )
        db.session.add(lab)
        db.session.commit()
        flash('Анализ добавлен', 'success')
        return redirect(url_for('patient_detail', patient_id=hosp.patient_id))
    return render_template('lab_form.html', hosp=hosp, lab=None, data={})

@app.route('/labs/<int:lab_id>/edit', methods=['GET', 'POST'])
def lab_edit(lab_id):
    lab = LabResult.query.get_or_404(lab_id)
    hosp = lab.hospitalization
    if request.method == 'POST':
        data = request.form
        errors = validate_lab_result(data)
        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('lab_form.html', hosp=hosp, lab=lab, data=data)
        def to_float(val):
            return float(val) if val else None
        lab.test_date = data.get('test_date') or None
        lab.crp = to_float(data.get('crp'))
        lab.ferritin = to_float(data.get('ferritin'))
        lab.d_dimer = to_float(data.get('d_dimer'))
        lab.platelets = to_float(data.get('platelets'))
        lab.lymphocytes = to_float(data.get('lymphocytes'))
        lab.leukocytes = to_float(data.get('leukocytes'))
        lab.creatinine = to_float(data.get('creatinine'))
        lab.troponin = to_float(data.get('troponin'))
        db.session.commit()
        flash('Анализ обновлён', 'success')
        return redirect(url_for('patient_detail', patient_id=hosp.patient_id))
    return render_template('lab_form.html', hosp=hosp, lab=lab, data=lab.__dict__)

@app.route('/labs/<int:lab_id>/delete', methods=['POST'])
def lab_delete(lab_id):
    lab = LabResult.query.get_or_404(lab_id)
    patient_id = lab.hospitalization.patient_id
    db.session.delete(lab)
    db.session.commit()
    flash('Анализ удалён', 'success')
    return redirect(url_for('patient_detail', patient_id=patient_id))

if __name__ == '__main__':
    app.run(debug=True)
