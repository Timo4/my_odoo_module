import logging

from odoo import models, fields

_logger = logging.getLogger(__name__)

class HospitalDisease(models.Model):
    _name = 'hospital.disease'
    _description = 'disease'

    name = fields.Char()
    description = fields.Text()

    hospital_visit_ids = fields.Many2many(
        comodel_name='hospital.visit',
        string="visit",
    )
