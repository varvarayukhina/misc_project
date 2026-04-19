# schemas/patient.py
# Описывает поля формы и валидацию для пациента

PATIENT_FIELDS = {
    'patient_code': {'label': 'Код пациента', 'type': 'text', 'required': True},
    'sex': {'label': 'Пол', 'type': 'select', 'options': ['male', 'female'], 'required': True},
    'age': {'label': 'Возраст (лет)', 'type': 'number', 'required': True},
    'diagnosis': {'label': 'Диагноз', 'type': 'text', 'required': True},
    'covid_history': {'label': 'COVID в анамнезе', 'type': 'select', 'options': ['yes', 'no']},
    'days_after_covid': {'label': 'Дней после COVID', 'type': 'number'},
}

def validate_patient(data):
    errors = []
    if not data.get('patient_code'):
        errors.append('Код пациента обязателен')
    if not data.get('sex'):
        errors.append('Пол обязателен')
    try:
        age = int(data.get('age', 0))
        if age < 0 or age > 18:
            errors.append('Возраст должен быть от 0 до 18 лет')
    except (ValueError, TypeError):
        errors.append('Возраст должен быть числом')
    return errors
