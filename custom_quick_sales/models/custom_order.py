from odoo import models,fields,api
from odoo.exceptions import ValidationError, UserError


class CustomOrder(models.Model):
    _name = 'custom.order'

    customer_id = fields.Many2one('res.partner')
    order_line_ids = fields.One2many("custom.order.line","order_id",string="Order Lines")
    invoice_id = fields.Many2one("account.move")
    total_amount = fields.Float(
        compute="_compute_total",
        store=True
    )

    @api.depends("order_line_ids.subtotal")
    def _compute_total(self):
        for rec in self:
            rec.total_amount = sum(rec.order_line_ids.mapped("subtotal"))

    def action_confirm(self):

        for line in self.order_line_ids:
            quant = self.env['stock.quant'].search([
                ('product_id', '=', line.product_id.id),
            ], limit=1)
            quant.inventory_quantity = quant.quantity - line.quantity
            quant.action_apply_inventory()
        print("nhd")

        invoice_lines = []

        for line in self.order_line_ids:
            invoice_lines.append((0, 0, {
                "product_id": line.product_id.id,
                "quantity": line.quantity,
                "price_unit": line.price,
                "discount": line.discount,
                "name": line.product_id.display_name,
            }))

        invoice = self.env["account.move"].create({
            "ref":self.id,
            "move_type": "out_invoice",
            "partner_id": self.customer_id.id,
            "invoice_line_ids": invoice_lines,
        })

        invoice.action_post()
        self.invoice_id = invoice.id
        return{
            'name':'Invoice',
            'type':'ir.actions.act_window',
            'res_model': 'account.move',
            'view_mode': 'form',
            'view_type': 'form',
            'target': 'current',
            'res_id': invoice.id
        }
