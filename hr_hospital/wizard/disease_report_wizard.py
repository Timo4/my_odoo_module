from datetime import datetime, time

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class HospitalDiseaseReportWizard(models.TransientModel):
    _name = 'hospital.disease.report.wizard'
    _description = 'Звіт по хворобах за місяць'

    doctor_ids = fields.Many2many('hospital.doctor', string='Лікарі')
    disease_ids = fields.Many2many('hospital.disease', string='Хвороби')
    date_from = fields.Date(string='З', required=True,
                            default=lambda self: fields.Date.today().replace(day=1))
    date_to = fields.Date(string='По', required=True,
                          default=fields.Date.today)

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        # якщо візард викликано з картки або списку лікарів, підставляємо вибраних
        if (self.env.context.get('active_model') == 'hospital.doctor'
                and 'doctor_ids' in fields_list):
            res['doctor_ids'] = [(6, 0, self.env.context.get('active_ids', []))]
        return res

    @api.constrains('date_from', 'date_to')
    def _check_dates(self):
        for rec in self:
            if rec.date_from and rec.date_to and rec.date_from > rec.date_to:
                raise ValidationError('Дата «З» не може бути пізнішою за дату «По».')

    def action_open_report(self):
        self.ensure_one()
        domain = [
            ('visit_datetime', '>=', datetime.combine(self.date_from, time.min)),
            ('visit_datetime', '<=', datetime.combine(self.date_to, time.max)),
        ]
        if self.doctor_ids:
            domain.append(('doctor_id', 'in', self.doctor_ids.ids))
        if self.disease_ids:
            domain.append(('disease_id', 'in', self.disease_ids.ids))
        return {
            'type': 'ir.actions.act_window',
            'name': 'Звіт по хворобах',
            'res_model': 'hospital.visit',
            'view_mode': 'list,form,pivot,graph',
            'domain': domain,
            'context': {'group_by': 'disease_id'},
        }