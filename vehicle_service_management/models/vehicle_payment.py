# -*- coding: utf-8 -*-
from odoo import fields, models, api
from odoo.exceptions import ValidationError


class VehiclePayment(models.Model):
    """Customer payment records linked to a service order."""
    _name = 'vehicle.payment'
    _description = 'Vehicle Service Payment'
    _rec_name = 'reference'

    service_order_id = fields.Many2one(
        'vehicle.service.order',
        string='Service Order',
        required=True,
        ondelete='cascade',
    )
    payment_date = fields.Date(
        string='Payment Date',
        default=fields.Date.today,
        required=True,
    )
    amount = fields.Float(string='Amount', required=True)
    payment_method = fields.Selection(
        [
            ('cash', 'Cash'),
            ('upi', 'UPI'),
            ('card', 'Card'),
        ],
        string='Payment Method',
        required=True,
        default='cash',
    )
    reference = fields.Char(string='Reference / Transaction ID')

    @api.constrains('amount')
    def _check_amount(self):
        """Amount must be positive."""
        for rec in self:
            if rec.amount <= 0:
                raise ValidationError("Payment amount must be greater than zero.")
