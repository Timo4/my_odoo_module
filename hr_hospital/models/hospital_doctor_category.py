from odoo import models, fields

class HospitalDoctorCategory(models.Model):
    _name = 'hospital.doctor.category'
    _description = 'Кваліфікація лікарів'
    _order = 'sequence, name'

    name = fields.Char(string='Назва', required=True)
    sequence = fields.Integer(string='Послідовність', default=10)
    is_intern = fields.Boolean(string='Категорія інтернів')
    doctor_ids = fields.One2many(
        'hospital.doctor',
        'category_id',
        string='Лікарі',
    )

    _name_unique = models.Constraint(
        'UNIQUE(name)',
        'Кваліфікація з такою назвою вже існує!',
    )