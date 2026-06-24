from odoo  import fields,models,api,_
from odoo.odoo.exceptions import ValidationError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    approval_state = fields.Selection([('approved', 'Approved'),])
