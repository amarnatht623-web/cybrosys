# -*- coding: utf-8 -*-
from odoo import fields, models, api
from odoo.exceptions import ValidationError, UserError


class VehicleServiceLine(models.Model):
    """Service labour / item lines linked to a service order."""
    _name = 'vehicle.service.line'
    _description = 'Vehicle Service Line'

    order_id = fields.Many2one(
        'vehicle.service.order',
        string='Service Order',
        required=True,
        ondelete='cascade',
    )
    product_id = fields.Many2one(
        'product.product',
        string='Service / Item',
        required=True,
    )
    description = fields.Char(string='Description')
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
        """Auto-fill description and unit price from product."""
        if self.product_id:
            self.description = self.product_id.name
            self.unit_price = self.product_id.lst_price

    @api.constrains('quantity')
    def _check_quantity(self):
        """Quantity must be greater than zero."""
        for line in self:
            if line.quantity <= 0:
                raise ValidationError("Service line quantity must be greater than zero.")
