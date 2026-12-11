from datetime import datetime, time, timedelta

import pytz

from odoo import Command, api, fields, models


class VisitReportWizard(models.TransientModel):
    _name = 'visit.report.wizard'
    _description = 'Звіт по візитах пацієнтів'

    doctor_ids = fields.Many2many('hospital.doctor', string='Лікарі')
    patient_ids = fields.Many2many('hospital.patient', string='Пацієнти')
    date_from = fields.Date(string='Початок періоду')
    date_to = fields.Date(string='Кінець періоду')
    only_done = fields.Boolean(string='Лише завершені візити')
    disease_id = fields.Many2one('hospital.disease', string='Хвороба')

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        ids = self.env.context.get('active_ids') or []
        model = self.env.context.get('active_model')
        if model == 'hospital.doctor':
            res['doctor_ids'] = [Command.set(ids)]
        elif model == 'hospital.patient':
            res['patient_ids'] = [Command.set(ids)]
        return res

    def _local_midnight_utc(self, day):
        """Північ локального дня користувача -> naive UTC datetime."""
        tz = pytz.timezone(self.env.user.tz or 'UTC')
        local = tz.localize(datetime.combine(day, time.min))
        return local.astimezone(pytz.utc).replace(tzinfo=None)

    def action_show_visits(self):
        self.ensure_one()
        domain = []
        if self.doctor_ids:
            domain.append(('doctor_id', 'in', self.doctor_ids.ids))
        if self.patient_ids:
            domain.append(('patient_id', 'in', self.patient_ids.ids))
        if self.date_from:
            domain.append(('planned_datetime', '>=', self._local_midnight_utc(self.date_from)))
        if self.date_to:
            # строго менше початку НАСТУПНОГО дня, тож весь останній день входить
            next_day = self.date_to + timedelta(days=1)
            domain.append(('planned_datetime', '<', self._local_midnight_utc(next_day)))
        if self.only_done:
            domain.append(('state', '=', 'done'))
        if self.disease_id:
            domain.append(('disease_id', '=', self.disease_id.id))
        return {
            'type': 'ir.actions.act_window',
            'name': 'Візити',
            'res_model': 'hospital.visit',
            'view_mode': 'list,form',
            'domain': domain,
        }