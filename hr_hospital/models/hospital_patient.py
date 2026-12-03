import logging

from odoo import models, fields

_logger = logging.getLogger(__name__)


class HospitalPatient(models.Model):
    _name = 'hospital.patient'
    _description = 'patient'
    
    name = fields.Char()
    description = fields.Text()