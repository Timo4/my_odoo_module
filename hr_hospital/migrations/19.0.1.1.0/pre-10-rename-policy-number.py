"""Перейменовує колонку insurance_policy на policy_number.

pre-: стара колонка ще є, нової ще немає. Без скрипта Odoo створить
порожню policy_number і видалить стару разом із даними. На етапі
post- перейменовувати вже пізно.
"""


def _column_exists(cr, column):
    cr.execute("""
        SELECT 1 FROM information_schema.columns
         WHERE table_schema = current_schema
           AND table_name = 'hospital_patient' AND column_name = %s
    """, [column])
    return bool(cr.fetchone())


def migrate(cr, version):
    if (_column_exists(cr, 'insurance_policy')
            and not _column_exists(cr, 'policy_number')):
        cr.execute("""
            ALTER TABLE hospital_patient
            RENAME COLUMN insurance_policy TO policy_number
        """)