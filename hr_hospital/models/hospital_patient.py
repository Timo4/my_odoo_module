from odoo import models, fields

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
    
    insurance_policy = fields.Char(string='Номер страхового поліса', size=20)