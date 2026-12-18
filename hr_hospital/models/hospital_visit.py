from odoo import api, fields, models
from odoo.exceptions import UserError

class HospitalVisit(models.Model):
    _name = 'hospital.visit'
    _inherit = ['mail.thread']
    _description = 'Візит пацієнта'
    _order = 'planned_datetime desc'

    state = fields.Selection(
        [('planned', 'Заплановано'), ('done', 'Завершено'), ('cancelled', 'Скасовано')],
        string='Статус візиту', default='planned', required=True, tracking=True
    )
    planned_datetime = fields.Datetime(string='Запланована дата та час', required=True)
    visit_datetime = fields.Datetime(string='Дата та час візиту')
    doctor_id = fields.Many2one('hospital.doctor', string='Лікар', required=True, tracking=True)
    patient_id = fields.Many2one('hospital.patient', string='Пацієнт', required=True)
    summary = fields.Html(string='Епікриз')
    disease_id = fields.Many2one('hospital.disease', string='Хвороба')
    active = fields.Boolean(default=True)
    
    visit_same_disease_count = fields.Integer(compute='_compute_same_disease_count')

    # 3.5.1
    def write(self, vals):
        protected = {'planned_datetime', 'visit_datetime', 'doctor_id'}
        if protected & set(vals) and any(rec.state == 'done' for rec in self):
            raise UserError('Не можна змінювати дату, час або лікаря візиту, що вже відбувся.')
        # 3.5.2 (архівація)
        if vals.get('active') is False and any(rec.state == 'done' for rec in self):
            raise UserError('Не можна архівувати візит, що вже відбувся.')
        return super().write(vals)

    # 3.5.2 (видалення)
    @api.ondelete(at_uninstall=False)
    def _unlink_except_done(self):
        if any(rec.state == 'done' for rec in self):
            raise UserError('Не можна видаляти візит, що вже відбувся.')
    
    def action_open_same_disease_visits(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Візити з цим захворюванням',
            'res_model': 'hospital.visit',
            'view_mode': 'list,form',
            'domain': [('disease_id', '=', self.disease_id.id)],
            'context': {'default_disease_id': self.disease_id.id},
        }
    
    @api.depends('disease_id')
    def _compute_same_disease_count(self):
        for rec in self:
            rec.visit_same_disease_count = self.search_count(
                [('disease_id', '=', rec.disease_id.id)]) if rec.disease_id else 0
                
    @api.model
    def _overdue_domain(self):
        return [('state', '=', 'planned'),
                ('visit_datetime', '<', fields.Datetime.now())]

    def action_cancel_overdue(self):
        """Скасовує протерміновані візити серед поточного набору записів."""
        overdue = self.filtered_domain(self._overdue_domain())
        overdue.write({'state': 'cancelled'})
        return True

    @api.model
    def cron_cancel_overdue(self):
        """Для крону: знаходить усі протерміновані візити і скасовує їх."""
        self.search(self._overdue_domain()).action_cancel_overdue()

