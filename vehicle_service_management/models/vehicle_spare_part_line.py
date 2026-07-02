# -*- coding: utf-8 -*-
from odoo import fields, models, api
from odoo.exceptions import ValidationError


class VehicleSparePart(models.Model):
    """Spare parts lines linked to a service order.
    Products are filtered to the 'Spare Parts' category.
    """
    _name = 'vehicle.spare.part.line'
    _description = 'Vehicle Spare Part Line'

    order_id = fields.Many2one(
        'vehicle.service.order',
        string='Service Order',
        required=True,
        ondelete='cascade',
    )
    product_id = fields.Many2one(
        'product.product',
        string='Spare Part',
        required=True,
        domain="[('categ_id.name', '=', 'Spare Parts')]",
    )
    quantity = fields.Float(string='Quantity', default=1.0)
    unit_price = fields.Float(string='Unit Price')
    subtotal = fields.Float(
        string='Subtotal',
        compute='_compute_subtotal',
        store=True,
    )

    @api.depends('quantity', 'unit_price')
    def _compute_subtotal(self):
        """Compute subtotal as quantity × unit_price."""
        for line in self:
            line.subtotal = line.quantity * line.unit_price

    @api.onchange('product_id')
    def _onchange_product_id(self):
        """Auto-fill unit price from product standard price."""
        if self.product_id:
            self.unit_price = self.product_id.lst_price

    @api.constrains('quantity')
    def _check_quantity(self):
        """Quantity must be greater than zero."""
        for line in self:
            if line.quantity <= 0:
                raise ValidationError("Spare part quantity must be greater than zero.")
