from odoo import api, fields, models


class HospitalDoctorHistory(models.Model):
    _name = 'hospital.doctor.history'
    _description = 'Історія персональних лікарів'
    _order = 'appointment_date desc, id desc'

    patient_id = fields.Many2one(
        'hospital.patient',
        string='Пацієнт',
        required=True,
        ondelete='cascade',
    )
    doctor_id = fields.Many2one(
        'hospital.doctor',
        string='Лікар',
        required=True,
        ondelete='restrict',
    )
    appointment_date = fields.Date(
        string='Дата призначення',
        required=True,
        default=fields.Date.context_today,
    )
    change_date = fields.Date(string='Дата зміни лікаря')
    active = fields.Boolean(string='Активний', default=True)

    _check_dates = models.Constraint(
        'CHECK(change_date IS NULL OR change_date >= appointment_date)',
        'Дата зміни лікаря не може бути раніше дати призначення!',
    )
    
    @api.onchange('appointment_date', 'change_date')
    def _onchange_dates(self):
        for rec in self:
            if (
                rec.appointment_date
                and rec.change_date
                and rec.change_date < rec.appointment_date
            ):
                return {
                    'warning': {
                        'title': 'Некоректні дати',
                        'message': 'Дата зміни лікаря не може бути раніше ніж дата призначення',
                    }
                }
     
    @api.depends(
        'patient_id.name',
        'doctor_id.name',
        'doctor_id.category_id.name',
        'appointment_date',
    )
    def _compute_display_name(self):
        for rec in self:
            category = rec.doctor_id.category_id.name
            name = f"{rec.patient_id.name or ''} - {rec.doctor_id.name or ''}"
            if category:
                name += f' ({category})'
            if rec.appointment_date:
                name += f" {rec.appointment_date.strftime('%d.%m.%Y')}"
            rec.display_name = name