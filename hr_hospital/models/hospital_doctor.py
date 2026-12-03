import logging

from odoo import models, fields

_logger = logging.getLogger(__name__)

class HospitalDoctor(models.Model):
    _name = 'hospital.doctor'
    _description = 'doctor'
    
    name = fields.Char()
    description = fields.Text()