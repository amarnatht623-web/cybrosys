from odoo import fields,models
from odoo.exceptions import ValidationError


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    def action_confirm(self):
        print('ff')
        for record in self:
            if not record.partner_id.is_blacklist:
                print(record)
                raise ValidationError('fhfhf')
        return super().action_confirm()