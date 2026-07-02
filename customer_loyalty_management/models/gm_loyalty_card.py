# -*- coding: utf-8 -*-
from odoo import fields, models, api


class GmLoyaltyCard(models.Model):
    _name = 'gm.loyalty.card'
    _description = 'Customer Loyalty Card'
    _rec_name = 'card_number'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    customer_id = fields.Many2one(
        'res.partner',
        string='Customer',
        required=True,
        tracking=True,
    )
    program_id = fields.Many2one(
        'gm.loyalty.program',
        string='Loyalty Program',
        required=True,
        tracking=True,
    )
    card_number = fields.Char(
        string='Card Number',
        required=True,
        readonly=True,
        copy=False,
        default='New',
        tracking=True,
    )
    available_points = fields.Float(
        string='Available Points',
        default=0.0,
        tracking=True,
    )
    redeemed_points = fields.Float(
        string='Redeemed Points',
        default=0.0,
        tracking=True,
    )
    issue_date = fields.Date(
        string='Issue Date',
        default=fields.Date.today,
        required=True,
        tracking=True,
    )
    expiry_date = fields.Date(
        string='Expiry Date',
        tracking=True,
    )
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('active', 'Active'),
            ('expired', 'Expired'),
            ('blocked', 'Blocked'),
        ],
        string='Status',
        default='draft',
        tracking=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('card_number', 'New') == 'New':
                vals['card_number'] = self.env['ir.sequence'].next_by_code(
                    'gm.loyalty.card'
                ) or 'New'
        return super(GmLoyaltyCard, self).create(vals_list)

    def add_points(self, amount_spent):
        self.ensure_one()
        if self.state != 'active':
            return 0.0
        prog = self.program_id
        if not prog or amount_spent < prog.minimum_purchase:
            return 0.0
        points_earned = amount_spent * prog.point_per_rupee
        self.write({'available_points': self.available_points + points_earned})
        self.message_post(
            body=f"✅ {points_earned:.2f} points added for ₹{amount_spent:.2f} purchase. "
                 f"Total available: {self.available_points:.2f} pts."
        )
        return points_earned

    def redeem_points(self, points_to_redeem):
        self.ensure_one()
        if self.state != 'active':
            return False
        if points_to_redeem > self.available_points:
            return False
        self.write({
            'available_points': self.available_points - points_to_redeem,
            'redeemed_points': self.redeemed_points + points_to_redeem,
        })
        self.message_post(
            body=f"🎁 {points_to_redeem:.2f} points redeemed. "
                 f"Remaining: {self.available_points:.2f} pts."
        )
        return True

    models.Constraint(
        'UNIQUE(card_number)',
        'Card number must be unique.',
    )
