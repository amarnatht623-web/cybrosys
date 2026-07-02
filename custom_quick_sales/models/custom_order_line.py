from odoo import models, fields,api


class CustomOrderLine(models.Model):
    _name = "custom.order.line"
    _description = "Custom Quick Sales Order Line"

    order_id = fields.Many2one("custom.order",string="Order",required=True,)
    product_id = fields.Many2one("product.product",string="Product",required=True,)
    quantity = fields.Float(string="Quantity",default=1.0,required=True,)
    price = fields.Float(string="Unit Price")

    discount = fields.Float(string="Discount",default=0,)

    subtotal = fields.Float(string="Subtotal",compute="_compute_subtotal", store=True,)

    available_qty = fields.Float(
        string="Available Stock",
        related="product_id.qty_available",
        readonly=True,
    )

    @api.onchange("product_id")
    def _onchange_product(self):
        if self.product_id:
            self.price = self.product_id.lst_price

    @api.depends("quantity", "price", "discount")
    def _compute_subtotal(self):
        for line in self:
            amount = line.quantity * line.price
            line.subtotal = amount - (amount * line.discount / 100)