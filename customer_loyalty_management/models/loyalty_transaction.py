# -*- coding: utf-8 -*-
from odoo import fields, models, api


class GmLoyaltyTransaction(models.Model):
    _name = 'gm.loyalty.transaction'
    _description = 'Loyalty Transaction'
    _rec_name = 'name'
    _order = 'transaction_date desc, id desc'

    name = fields.Char(
        string='Transaction Number',
        required=True,
        copy=False,
        readonly=True,
        default='New',
    )
    card_id = fields.Many2one(
        'gm.loyalty.card',
        string='Loyalty Card',
        required=True,
    )
    customer_id = fields.Many2one(
        'res.partner',
        string='Customer',
        required=True,
    )
    transaction_type = fields.Selection(
        [
            ('earn', 'Earn'),
            ('redeem', 'Redeem'),
            ('expire', 'Expire'),
            ('adjustment', 'Adjustment'),
        ],
        string='Transaction Type',
        required=True,
    )
    points = fields.Float(
        string='Points',
        required=True,
    )
    transaction_date = fields.Datetime(
        string='Transaction Date',
        required=True,
        default=fields.Datetime.now,
    )
    sale_order_id = fields.Many2one(
        'sale.order',
        string='Related Sales Order',
        required=False,
    )
    invoice_id = fields.Many2one(
        'account.move',
        string='Related Customer Invoice',
        required=False,
    )
    remarks = fields.Text(
        string='Remarks',
        required=False,
    )
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('confirmed', 'Confirmed'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        required=True,
        default='draft',
    )
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        default=lambda self: self.env.company,
        required=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'gm.loyalty.transaction'
                ) or 'New'
        return super().create(vals_list)

    def action_confirm(self):
        for rec in self:
            rec.state = 'confirmed'

    def action_cancel(self):
        for rec in self:
            rec.state = 'cancelled'
