"""
generate_data.py — генерация синтетических данных пациентов с MIS-C.

Запустить ОДИН раз перед стартом приложения:
    python generate_data.py

Создаст файл instance/misc_db.sqlite3 с 50 пациентами.
"""

import random
import os
import sys
from datetime import date, timedelta

# Нужно добавить корень проекта в путь, чтобы импорты сработали
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import app
from database import db
from models.patient import Patient
from models.hospitalization import Hospitalization
from models.lab_result import LabResult

random.seed(42)

def rand_date(start_year=2021, end_year=2023):
    start = date(start_year, 1, 1)
    end = date(end_year, 12, 31)
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))

def lab_values_for_severity(severity):
    """Генерирует реалистичные лабораторные показатели в зависимости от тяжести."""
    if severity == 'severe':
        crp = round(random.uniform(150, 320), 1)
        ferritin = round(random.uniform(800, 2500), 0)
        d_dimer = round(random.uniform(2.0, 8.0), 2)
        platelets = round(random.uniform(80, 160), 0)
        lymphocytes = round(random.uniform(0.3, 0.9), 2)
        leukocytes = round(random.uniform(10, 20), 1)
        creatinine = round(random.uniform(70, 150), 1)
        troponin = round(random.uniform(0.05, 0.5), 3)
    elif severity == 'moderate':
        crp = round(random.uniform(60, 160), 1)
        ferritin = round(random.uniform(300, 900), 0)
        d_dimer = round(random.uniform(0.8, 3.0), 2)
        platelets = round(random.uniform(120, 220), 0)
        lymphocytes = round(random.uniform(0.6, 1.4), 2)
        leukocytes = round(random.uniform(7, 14), 1)
        creatinine = round(random.uniform(50, 100), 1)
        troponin = round(random.uniform(0.01, 0.1), 3)
    else:  # mild
        crp = round(random.uniform(20, 80), 1)
        ferritin = round(random.uniform(100, 400), 0)
        d_dimer = round(random.uniform(0.3, 1.2), 2)
        platelets = round(random.uniform(150, 280), 0)
        lymphocytes = round(random.uniform(0.8, 2.0), 2)
        leukocytes = round(random.uniform(5, 10), 1)
        creatinine = round(random.uniform(35, 70), 1)
        troponin = round(random.uniform(0.0, 0.04), 3)
    return crp, ferritin, d_dimer, platelets, lymphocytes, leukocytes, creatinine, troponin

with app.app_context():
    db.drop_all()
    db.create_all()

    severity_choices = ['mild', 'moderate', 'severe']
    severity_weights = [0.30, 0.45, 0.25]

    for i in range(1, 51):
        sex = random.choice(['male', 'female'])
        age = random.randint(1, 16)
        days_after = random.randint(14, 45)

        patient = Patient(
            patient_code=f'MIS{i:03d}',
            sex=sex,
            age=age,
            diagnosis='MIS-C',
            covid_history='yes',
            days_after_covid=days_after,
        )
        db.session.add(patient)
        db.session.flush()  # получаем patient.id

        # Каждый пациент имеет 1–2 госпитализации
        n_hosp = random.choices([1, 2], weights=[0.85, 0.15])[0]
        for j in range(n_hosp):
            severity = random.choices(severity_choices, weights=severity_weights)[0]
            icu = 'yes' if severity == 'severe' and random.random() < 0.75 else \
                  'yes' if severity == 'moderate' and random.random() < 0.15 else 'no'
            outcome = 'complications' if icu == 'yes' and random.random() < 0.3 else 'recovered'

            adm_date = rand_date()
            stay_days = random.randint(5, 21)
            dis_date = adm_date + timedelta(days=stay_days)

            hosp = Hospitalization(
                patient_id=patient.id,
                admission_date=str(adm_date),
                discharge_date=str(dis_date),
                severity=severity,
                icu_required=icu,
                fever='yes' if random.random() < 0.92 else 'no',
                outcome=outcome,
            )
            db.session.add(hosp)
            db.session.flush()

            # Каждая госпитализация: 1–3 записи анализов
            n_labs = random.randint(1, 3)
            for k in range(n_labs):
                lab_date = adm_date + timedelta(days=k * 3)
                crp, ferritin, d_dimer, platelets, lymphocytes, leukocytes, creatinine, troponin = \
                    lab_values_for_severity(severity)

                lab = LabResult(
                    hospitalization_id=hosp.id,
                    test_date=str(lab_date),
                    crp=crp,
                    ferritin=ferritin,
                    d_dimer=d_dimer,
                    platelets=platelets,
                    lymphocytes=lymphocytes,
                    leukocytes=leukocytes,
                    creatinine=creatinine,
                    troponin=troponin,
                )
                db.session.add(lab)

    db.session.commit()
    print("Готово! Сгенерировано:")
    print(f"  Пациентов:        {Patient.query.count()}")
    print(f"  Госпитализаций:   {Hospitalization.query.count()}")
    print(f"  Записей анализов: {LabResult.query.count()}")
    print()
    print("Теперь запускай: flask --app main run")
