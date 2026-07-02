from odoo import models,fields,api
from odoo.exceptions import ValidationError


class OfficeAssetRequestLine(models.Model):
    _name = 'office.asset.request.line'
    _description = 'Office Asset Request Line'

    request_id = fields.Many2one(
        'office.asset.request',
        string='Request Reference',
        ondelete='cascade',
        required=True,
    )
    asset_id = fields.Many2one(
        'office.asset',
        string='Asset',
        required=True,
    )
    quantity = fields.Integer(
        string='Quantity',
        default=1,
        required=True,
    )
    note = fields.Char(
        string='Note',
    )

    @api.constrains('quantity')
    def _check_quantity(self):
        for line in self:
            if line.quantity <= 0:
                raise ValidationError("Quantity must be greater than zero.")


