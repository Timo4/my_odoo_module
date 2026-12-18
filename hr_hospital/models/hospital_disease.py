from odoo import api, fields, models
from odoo.exceptions import ValidationError


class HospitalDisease(models.Model):
    _name = 'hospital.disease'
    _description = 'Хвороби'
    _parent_name = 'parent_id'
    _parent_store = True
    _order = 'complete_name'
    _rec_name = 'complete_name'

    name = fields.Char(string='Назва', required=True)
    parent_id = fields.Many2one(
        'hospital.disease',
        string='Батьківська хвороба',
        index=True,
        ondelete='cascade',
    )
    parent_path = fields.Char(index=True, unaccent=False)
    child_ids = fields.One2many('hospital.disease', 'parent_id', string='Дочірні хвороби')
    complete_name = fields.Char(
        string='Повна назва',
        compute='_compute_complete_name',
        recursive=True,
        store=True,
    )

    # 4.2
    def write(self, vals):
        if vals.get('parent_id'):
            ancestors = self.browse(vals['parent_id'])
            parent = ancestors
            while parent.parent_id:
                parent = parent.parent_id
                ancestors |= parent
            if any(rec in ancestors for rec in self):
                raise ValidationError(
                    'Хвороба не може бути батьківською для самої себе, '
                    'а також не можна створювати циклічні залежності.'
                )
        return super().write(vals)

    # 4.3
    @api.depends('name', 'parent_id.complete_name')
    def _compute_complete_name(self):
        for rec in self:
            if rec.parent_id:
                rec.complete_name = f'{rec.parent_id.complete_name} / {rec.name}'
            else:
                rec.complete_name = rec.name

    @api.depends('complete_name')
    def _compute_display_name(self):
        for rec in self:
            rec.display_name = rec.complete_name