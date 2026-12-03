import logging

from odoo import models, fields

_logger = logging.getLogger(__name__)

class HospitalDisease(models.Model):
    _name = 'hospital.visit'
    _description = 'visit'
    
    name = fields.Char()
    description = fields.Text()

    hospital_doctor_id = fields.Many2one(
        comodel_name='hospital.doctor',
        string="doctor",
    )
    
    hospital_patient_id = fields.Many2one(
        comodel_name='hospital.patient',
        string="patient",
    )
    
    hospital_disease_id = fields.Many2one(
        comodel_name='hospital.disease',
        string="disease",
    )