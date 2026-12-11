from odoo import api, fields, models
from odoo.exceptions import UserError

class HospitalVisit(models.Model):
    _name = 'hospital.visit'
    _description = 'Візит пацієнта'
    _order = 'planned_datetime desc'

    state = fields.Selection(
        [('planned', 'Заплановано'), ('done', 'Завершено'), ('cancelled', 'Скасовано')],
        string='Статус візиту', default='planned', required=True,
    )
    planned_datetime = fields.Datetime(string='Запланована дата та час', required=True)
    visit_datetime = fields.Datetime(string='Дата та час візиту')
    doctor_id = fields.Many2one('hospital.doctor', string='Лікар', required=True)
    patient_id = fields.Many2one('hospital.patient', string='Пацієнт', required=True)
    summary = fields.Html(string='Епікриз')
    disease_id = fields.Many2one('hospital.disease', string='Хвороба')
    active = fields.Boolean(default=True)

    # 3.5.1
    def write(self, vals):
        protected = {'planned_datetime', 'visit_datetime', 'doctor_id'}
        if protected & set(vals) and any(rec.state == 'done' for rec in self):
            raise UserError('Не можна змінювати дату, час або лікаря візиту, що вже відбувся.')
        # 3.5.2 (архівація)
        if vals.get('active') is False and any(rec.state == 'done' for rec in self):
            raise UserError('Не можна архівувати візит, що вже відбувся.')
        return super().write(vals)

    # 3.5.2 (видалення)
    @api.ondelete(at_uninstall=False)
    def _unlink_except_done(self):
        if any(rec.state == 'done' for rec in self):
            raise UserError('Не можна видаляти візит, що вже відбувся.')