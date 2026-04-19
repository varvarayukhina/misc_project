# schemas/hospitalization.py

HOSPITALIZATION_FIELDS = {
    'admission_date': {'label': 'Дата поступления', 'type': 'date', 'required': True},
    'discharge_date': {'label': 'Дата выписки', 'type': 'date'},
    'severity': {'label': 'Тяжесть', 'type': 'select', 'options': ['mild', 'moderate', 'severe'], 'required': True},
    'icu_required': {'label': 'ОРИТ', 'type': 'select', 'options': ['yes', 'no']},
    'fever': {'label': 'Лихорадка', 'type': 'select', 'options': ['yes', 'no']},
    'outcome': {'label': 'Исход', 'type': 'select', 'options': ['recovered', 'complications', 'transferred']},
}

def validate_hospitalization(data):
    errors = []
    if not data.get('admission_date'):
        errors.append('Дата поступления обязательна')
    if not data.get('severity'):
        errors.append('Тяжесть состояния обязательна')
    return errors
