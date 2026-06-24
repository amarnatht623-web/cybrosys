# -*- coding: utf-8 -*-
from email.policy import default
from odoo import fields, models, api
from odoo.orm.decorators import readonly


class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_blacklist = fields.Boolean(default=False)