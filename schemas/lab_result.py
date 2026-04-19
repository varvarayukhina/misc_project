# schemas/lab_result.py

LAB_FIELDS = {
    'test_date': {'label': 'Дата анализа', 'type': 'date'},
    'crp': {'label': 'СРБ (mg/L)', 'type': 'number'},
    'ferritin': {'label': 'Ферритин (ng/mL)', 'type': 'number'},
    'd_dimer': {'label': 'D-димер (mg/L)', 'type': 'number'},
    'platelets': {'label': 'Тромбоциты (×10⁹/L)', 'type': 'number'},
    'lymphocytes': {'label': 'Лимфоциты (×10⁹/L)', 'type': 'number'},
    'leukocytes': {'label': 'Лейкоциты (×10⁹/L)', 'type': 'number'},
    'creatinine': {'label': 'Креатинин (umol/L)', 'type': 'number'},
    'troponin': {'label': 'Тропонин (ng/mL)', 'type': 'number'},
}

def validate_lab_result(data):
    errors = []
    for field in ['crp', 'ferritin', 'd_dimer', 'platelets', 'lymphocytes', 'leukocytes', 'creatinine', 'troponin']:
        val = data.get(field)
        if val:
            try:
                float(val)
            except ValueError:
                errors.append(f'Поле "{field}" должно быть числом')
    return errors
