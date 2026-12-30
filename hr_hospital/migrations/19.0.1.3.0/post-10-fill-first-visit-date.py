"""Заповнює first_visit_date датою найранішого візиту.

post-: колонку first_visit_date Odoo створює під час оновлення схеми,
на етапі pre- її ще немає. Скасовані візити не враховуються.
"""


def migrate(cr, version):
    cr.execute("""
        UPDATE hospital_patient p
           SET first_visit_date = v.first_date
          FROM (SELECT patient_id,
                       MIN((COALESCE(visit_datetime, planned_datetime)
                            AT TIME ZONE 'UTC'
                            AT TIME ZONE 'Europe/Kyiv')::date) AS first_date
                  FROM hospital_visit
                 WHERE state != 'cancelled'
                 GROUP BY patient_id) v
         WHERE p.id = v.patient_id AND p.first_visit_date IS NULL
    """)