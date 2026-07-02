# -*- coding: utf-8 -*-
from odoo import fields, models, api


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    loyalty_points_processed = fields.Boolean(
        string='Loyalty Points Processed',
        default=False,
        copy=False,
        readonly=True,
    )
    #
    # def action_confirm(self):
    #     """Automatically award loyalty points when a sales order is confirmed."""
    #     res = super(SaleOrder, self).action_confirm()
    #     for order in self:
    #         if not order.loyalty_points_processed:
    #             order._process_loyalty_points()
    #     return res
    #
    # def _process_loyalty_points(self):
    #     """Award points to the customer's loyalty card based on the order total."""
    #     self.ensure_one()
    #     partner = self.partner_id
    #     card = self.env['gm.loyalty.card'].search([
    #         ('customer_id', '=', partner.id),
    #         ('state', '=', 'active')
    #     ], limit=1)
    #
    #     # If no active card found, check for a draft card or auto-generate a new active card
    #     if not card:
    #         draft_card = self.env['gm.loyalty.card'].search([
    #             ('customer_id', '=', partner.id),
    #             ('state', '=', 'draft')
    #         ], limit=1)
    #         if draft_card:
    #             draft_card.write({'state': 'active'})
    #             card = draft_card
    #         else:
    #             program = self.env['gm.loyalty.program'].search([('active', '=', True)], limit=1)
    #             if program:
    #                 card = self.env['gm.loyalty.card'].create({
    #                     'customer_id': partner.id,
    #                     'program_id': program.id,
    #                     'state': 'active',
    #                 })
    #
    #     if card:
    #         program = card.program_id
    #         if self.amount_total >= program.minimum_purchase:
    #             points_earned = self.amount_total * program.point_per_rupee
    #             card.write({
    #                 'available_points': card.available_points + points_earned
    #             })
    #             card.message_post(
    #                 body=f"✅ {points_earned:.2f} points earned from purchase (Sales Order: {self.name})."
    #             )
    #             self.message_post(
    #                 body=f"🎉 Earned {points_earned:.2f} loyalty points. Loyalty Card: {card.card_number}."
    #             )
    #         self.write({'loyalty_points_processed': True})
