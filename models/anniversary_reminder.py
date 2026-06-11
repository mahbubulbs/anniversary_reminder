# -*- coding: utf-8 -*-

from odoo import api, fields, models


class AnniversaryReminder(models.Model):
    _name = 'anniversary.reminder'
    _description = 'Anniversary Reminder'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'anniversary_date, name'

    name = fields.Char(required=True, tracking=True)
    spouse_name = fields.Char(tracking=True)
    anniversary_date = fields.Date(required=True, tracking=True)
    email = fields.Char(tracking=True)
    phone = fields.Char(tracking=True)
    years_married = fields.Integer(
        compute='_compute_years_married',
        store=True,
    )
    active = fields.Boolean(default=True)
    state = fields.Selection(
        selection=[
            ('new', 'New'),
            ('reminded', 'Reminded'),
            ('wished', 'Wished'),
        ],
        default='new',
        required=True,
        tracking=True,
    )
    notes = fields.Text()
    is_anniversary_today = fields.Boolean(
        string='Anniversary Today',
        compute='_compute_is_anniversary_today',
        search='_search_is_anniversary_today',
    )
    last_reminder_year = fields.Integer(
        string='Last Reminder Year',
        readonly=True,
        help='Year when the anniversary was last marked as reminded.',
    )

    @api.depends('anniversary_date')
    def _compute_years_married(self):
        today = fields.Date.context_today(self)
        for record in self:
            if not record.anniversary_date:
                record.years_married = 0
                continue
            years = today.year - record.anniversary_date.year
            if (today.month, today.day) < (
                record.anniversary_date.month,
                record.anniversary_date.day,
            ):
                years -= 1
            record.years_married = max(years, 0)

    @api.depends('anniversary_date')
    def _compute_is_anniversary_today(self):
        today = fields.Date.context_today(self)
        for record in self:
            record.is_anniversary_today = bool(
                record.anniversary_date
                and record.anniversary_date.month == today.month
                and record.anniversary_date.day == today.day
            )

    def _search_is_anniversary_today(self, operator, value):
        if operator not in ('=', '!=') or not isinstance(value, bool):
            return NotImplemented

        today = fields.Date.context_today(self)
        records = self.search([('anniversary_date', '!=', False)])
        matching_ids = records.filtered(
            lambda r: (
                r.anniversary_date.month == today.month
                and r.anniversary_date.day == today.day
            )
        ).ids
        is_equal = (operator == '=' and value) or (operator == '!=' and not value)
        return [('id', 'in' if is_equal else 'not in', matching_ids)]

    def _send_anniversary_notification(self):
        """Send anniversary email. Hook for future notification integration."""
        template = self.env.ref(
            'anniversary_reminder.email_template_anniversary_wish',
            raise_if_not_found=False,
        )
        if not template:
            return

        for record in self:
            if not record.email:
                continue
            template.send_mail(record.id, force_send=True)
            record.state = 'wished'

    def action_send_anniversary_wish(self):
        """Manual action to send anniversary wish email."""
        self._send_anniversary_notification()
        return True

    def action_mark_wished(self):
        for record in self:
            record.state = 'wished'
        return True

    def action_reset_new(self):
        for record in self:
            record.state = 'new'
            record.last_reminder_year = False
        return True

    @api.model
    def _cron_anniversary_reminder(self):
        """Daily cron: flag today's anniversaries as reminded."""
        today = fields.Date.context_today(self)
        records = self.search([
            ('active', '=', True),
            ('anniversary_date', '!=', False),
            ('state', 'in', ['new', 'wished']),
        ])
        anniversary_records = records.filtered(
            lambda r: (
                r.anniversary_date.month == today.month
                and r.anniversary_date.day == today.day
            )
        )
        for record in anniversary_records:
            # Skip if already reminded this year
            if record.last_reminder_year == today.year:
                continue
            record.write({
                'state': 'reminded',
                'last_reminder_year': today.year,
            })
            # Future: uncomment to enable automatic email sending
            # record._send_anniversary_notification()
