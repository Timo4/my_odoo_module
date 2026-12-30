from odoo import Command, api, fields, models
from odoo.exceptions import UserError


class MassReassignDoctorWizard(models.TransientModel):
    _name = 'mass.reassign.doctor.wizard'
    _description = 'Масове перевизначення персонального лікаря'

    doctor_id = fields.Many2one('hospital.doctor', string='Новий лікар', required=True)
    change_date = fields.Date(string='Дата зміни', default=fields.Date.context_today)
    patient_ids = fields.Many2many('hospital.patient', string='Пацієнти')

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if self.env.context.get('active_model') == 'hospital.patient':
            res['patient_ids'] = [Command.set(self.env.context.get('active_ids', []))]
        return res

    def action_reassign(self):
        self.ensure_one()
        if not self.patient_ids:
            raise UserError('Не вибрано жодного пацієнта.')
        history = self.env['hospital.doctor.history']
        for patient in self.patient_ids:
            if patient.personal_doctor_id == self.doctor_id:
                continue
            # закриваємо поточний запис історії
            history.search([
                ('patient_id', '=', patient.id),
                ('active', '=', True),
            ]).write({'change_date': self.change_date, 'active': False})
            # новий запис історії
            history.create({
                'patient_id': patient.id,
                'doctor_id': self.doctor_id.id,
                'appointment_date': self.change_date,
            })
            patient.personal_doctor_id = self.doctor_id
        return {'type': 'ir.actions.act_window_close'}