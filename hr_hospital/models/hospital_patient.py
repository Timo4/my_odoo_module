from odoo import fields, models

class HospitalPatient(models.Model):
    _name = 'hospital.patient'
    _inherit = ['hospital.medic.info']
    _description = 'patient'

    name = fields.Char()
    description = fields.Text()

    personal_doctor_id = fields.Many2one('hospital.doctor', string='Персональний лікар')
    doctor_history_ids = fields.One2many(
        'hospital.doctor.history', 'patient_id', string='Історія персональних лікарів',
    )

    policy_number  = fields.Char(string='Номер страхового поліса', size=20)
    policy_number_note = fields.Char(string='Початкове значення поліса')

    visit_count = fields.Integer(compute='_compute_visit_count')
    first_visit_date = fields.Date(string='Дата першого візиту')
    
    user_id = fields.Many2one('res.users', string='Користувач системи')

    def _compute_visit_count(self):
        data = self.env['hospital.visit']._read_group(
            [('patient_id', 'in', self.ids)], ['patient_id'], ['__count'])
        counts = {patient.id: count for patient, count in data}
        for rec in self:
            rec.visit_count = counts.get(rec.id, 0)

    def action_open_visit_history(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Історія візитів',
            'res_model': 'hospital.visit',
            'view_mode': 'list,form,calendar',
            'domain': [('patient_id', '=', self.id)],
            'context': {'default_patient_id': self.id},
        }

    def action_create_visit(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Запис до лікаря',
            'res_model': 'hospital.visit',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_patient_id': self.id,
                'default_doctor_id': self.personal_doctor_id.id,
                'default_state': 'planned',
            },
        }