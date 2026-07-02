from odoo import models, fields, api
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = 'sale.order'


    approval_state = fields.Selection([
        ('to_approve', 'To Approve'),
        ('approved', 'Approved'),
    ], string="Approval Status", default=False)

    show_approval = fields.Boolean(
        compute="_compute_show_approval",
        store=True
    )

    @api.depends('amount_total')
    def _compute_show_approval(self):
        for rec in self:
            rec.show_approval = rec.amount_total >= 25000

    def action_approve(self):
        self.ensure_one()
        self.approval_state = 'approved'

    def action_quotation_send(self):
        for rec in self:
            if rec.amount_total >= 25000 and rec.approval_state != 'approved':
                raise UserError(
                    "This quotation requires approval before sending to the customer."
                )
        return super().action_quotation_send()

    @api.model_create_multi
    def create(self, vals_list):
        orders = super().create(vals_list)
        for order in orders:
            if order.amount_total >= 25000:
                order.approval_state = 'to_approve'
        return orders

    def write(self, vals):
        res = super().write(vals)
        for order in self:
            if order.amount_total >= 25000 and not order.approval_state:
                order.approval_state = 'to_approve'
        return res