from odoo import api, fields, models
from odoo.exceptions import ValidationError

class HospitalDoctor(models.Model):
    _name = 'hospital.doctor'
    _inherit = ['hospital.medic.info']
    _description = 'doctor'
    
    name = fields.Char()
    description = fields.Text()
    
    category_id = fields.Many2one(
        'hospital.doctor.category',
        string='Кваліфікація',
        ondelete='restrict',
    )
    
    user_id = fields.Many2one('res.users', string='Користувач системи')
    
    is_intern = fields.Boolean(
        string='Лікар є інтерном', compute='_compute_is_intern', store=True,
    )
    
    mentor_id = fields.Many2one(
        'hospital.doctor', string='Ментор',
        domain="[('id', '!=', id), ('mentor_id', '=', False)]")
        
    intern_ids = fields.One2many('hospital.doctor', 'mentor_id', string='Інтерни')
    
    visit_ids = fields.One2many('hospital.visit', 'doctor_id', string='Візити')
    patient_ids = fields.One2many(
        'hospital.patient', 'personal_doctor_id', string='Пацієнти')

    @api.depends('category_id.is_intern')
    def _compute_is_intern(self):
        """
        Обрав варінт додавши ознаку в категорії, що ця категорія являється інтерном. 
        Це надійніше, ніж наприклад порівнювати назву категорії.
        """
        for rec in self:
            rec.is_intern = rec.category_id.is_intern

    @api.constrains('mentor_id')
    def _check_mentor_not_intern(self):
        for rec in self:
            if rec.mentor_id and rec.mentor_id.is_intern:
                raise ValidationError('Ментором не може бути лікар, який сам є інтерном.')
    
    def action_create_visit(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Запис до лікаря',
            'res_model': 'hospital.visit',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_doctor_id': self.id,
                'default_state': 'planned',
            },
        }