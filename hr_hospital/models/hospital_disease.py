from odoo import api, fields, models
from odoo.exceptions import ValidationError


class HospitalDisease(models.Model):
    _name = 'hospital.disease'
    _description = 'Diseases'
    _parent_name = 'parent_id'
    _parent_store = True
    _order = 'name'
    _rec_name = 'name'

    name = fields.Char(string='Name', required=True, translate=True)
    parent_id = fields.Many2one(
        'hospital.disease',
        string='Parent disease',
        index=True,
        ondelete='cascade',
    )
    parent_path = fields.Char(index=True, unaccent=False)
    child_ids = fields.One2many('hospital.disease', 'parent_id', string='Child diseases')
    complete_name = fields.Char(
        string='Full name',
        compute='_compute_complete_name',
        recursive=True,
    )

    # 4.2
    def write(self, vals):
         """Забороняє циклічні залежності між хворобами."""
        if vals.get('parent_id'):
            ancestors = self.browse(vals['parent_id'])
            parent = ancestors
            while parent.parent_id:
                parent = parent.parent_id
                ancestors |= parent
            if any(rec in ancestors for rec in self):
                raise ValidationError(self.env._('A disease cannot be its own parent and circular dependencies are not allowed.'))
        return super().write(vals)

    # 4.3
    @api.depends('name', 'parent_id.complete_name')
    @api.depends_context('lang')
    def _compute_complete_name(self):
        """Будує повну назву з урахуванням батьківських хвороб."""
        for rec in self:
            if rec.parent_id:
                rec.complete_name = f'{rec.parent_id.complete_name} / {rec.name}'
            else:
                rec.complete_name = rec.name

    @api.depends('complete_name')
    @api.depends_context('lang')
    def _compute_display_name(self):
        """Показує повну назву хвороби."""
        for rec in self:
            rec.display_name = rec.complete_name