"""Готує policy_number до перетворення Char -> Integer.

pre-: тип колонки Odoo змінює під час оновлення схеми, тому дані треба
виправити раніше, інакше до post- оновлення не дійде. Значення, які не
можна перетворити без втрат, переносяться в policy_number_note.
"""


def migrate(cr, version):
    cr.execute("""
        SELECT data_type FROM information_schema.columns
         WHERE table_schema = current_schema
           AND table_name = 'hospital_patient'
           AND column_name = 'policy_number'
    """)
    row = cr.fetchone()
    if not row or row[0] != 'character varying':
        return
    cr.execute("""
        ALTER TABLE hospital_patient
        ADD COLUMN IF NOT EXISTS policy_number_note varchar
    """)
    cr.execute("""
        UPDATE hospital_patient
           SET policy_number_note = NULLIF(policy_number, ''),
               policy_number = NULL
         WHERE policy_number IS NOT NULL
           AND NOT CASE WHEN policy_number ~ '^(0|[1-9][0-9]{0,9})$'
                        THEN policy_number::bigint <= 2147483647
                        ELSE false END
    """)