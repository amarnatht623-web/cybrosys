# -*- coding: utf-8 -*-
from odoo import fields, models, api
from odoo.exceptions import UserError


class VsmMechanicReportWizard(models.TransientModel):
    """Wizard to generate Mechanic-wise Work Report for a date range."""
    _name = 'vsm.mechanic.report.wizard'
    _description = 'Mechanic Work Report Wizard'

    date_from = fields.Date(
        string='Date From',
        required=True,
        default=lambda self: fields.Date.today().replace(day=1),
    )
    date_to = fields.Date(
        string='Date To',
        required=True,
        default=fields.Date.today,
    )
    mechanic_id = fields.Many2one(
        'hr.employee',
        string='Mechanic',
        help='Leave empty to include all mechanics.',
    )

    @api.constrains('date_from', 'date_to')
    def _check_dates(self):
        """Date From must not be after Date To."""
        for rec in self:
            if rec.date_from > rec.date_to:
                raise UserError("'Date From' cannot be after 'Date To'.")

    def action_print_report(self):
        """Print Mechanic Work Report PDF."""
        self.ensure_one()
        domain = [
            ('service_date', '>=', self.date_from),
            ('service_date', '<=', self.date_to),
        ]
        if self.mechanic_id:
            domain.append(('mechanic_id', '=', self.mechanic_id.id))

        orders = self.env['vehicle.service.order'].search(domain)
        if not orders:
            raise UserError(
                "No service orders found for the selected filters."
            )
        return self.env.ref(
            'vehicle_service_management.action_report_mechanic_work'
        ).report_action(orders, data={
            'date_from': str(self.date_from),
            'date_to': str(self.date_to),
            'mechanic_name': self.mechanic_id.name if self.mechanic_id else 'All Mechanics',
        })
