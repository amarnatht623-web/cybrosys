# -*- coding: utf-8 -*-
from odoo import fields, models


class GmLoyaltyProgram(models.Model):
    _name = 'gm.loyalty.program'
    _description = 'Customer Loyalty Program'
    _rec_name = 'name'

    name = fields.Char(string='Program Name', required=True)
    code = fields.Char(string='Program Code', required=True)
    active = fields.Boolean(string='Active', default=True)
    point_per_rupee = fields.Float(string='Points per ₹1', default=1.0)
    expiry_days = fields.Integer(string='Card Expiry (Days)', default=365)
    minimum_purchase = fields.Float(string='Minimum Purchase (₹)', default=0.0)
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        default=lambda self: self.env.company,
        required=True,
    )

    models.Constraint(
        'UNIQUE(code, company_id)',
        'Program code must be unique per company.',
    )
