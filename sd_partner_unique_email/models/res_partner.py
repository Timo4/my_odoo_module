from odoo import api, models
from odoo.exceptions import ValidationError


class ResPartner(models.Model):
    """Contacts with a unique email address."""

    _inherit = 'res.partner'

    @api.constrains('email')
    def _check_unique_email(self):
        """Reject an email already used by another contact, ignoring case."""
        partners = self.sudo().with_context(active_test=False)
        for partner in partners:
            email = partner.email_normalized
            if email and partners.search_count([
                ('email_normalized', '=', email),
                ('id', '!=', partner.id),
            ], limit=1):
                raise ValidationError(self.env._(
                    'Another contact already uses the email %s.', email))

    def copy_data(self, default=None):
        """Leave the email empty in a duplicated contact."""
        vals_list = super().copy_data(default=default)
        if 'email' not in (default or {}):
            for vals in vals_list:
                vals['email'] = False
        return vals_list
