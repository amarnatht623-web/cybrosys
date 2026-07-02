# -*- coding: utf-8 -*-
from odoo import fields, models, api


class AccountMove(models.Model):
    _inherit = 'account.move'

    loyalty_points_processed = fields.Boolean(
        string='Loyalty Points Processed',
        default=False,
        copy=False,
        readonly=True,
    )

    def write(self, vals):
        res = super(AccountMove, self).write(vals)
        for move in self:
            if (
                move.move_type == 'out_invoice'
                and move.payment_state in ('paid', 'in_payment')
                and not move.loyalty_points_processed
            ):
                move._process_loyalty_points()
        return res

    def _process_loyalty_points(self):
        self.ensure_one()
        partner = self.partner_id
        card = self.env['gm.loyalty.card'].search([
            ('customer_id', '=', partner.id),
            ('state', '=', 'active')
        ], limit=1)

        if not card:
            draft_card = self.env['gm.loyalty.card'].search([
                ('customer_id', '=', partner.id),
                ('state', '=', 'draft')
            ], limit=1)
            if draft_card:
                draft_card.action_activate()
                card = draft_card
            else:
                program = self.env['gm.loyalty.program'].search([('active', '=', True)], limit=1)
                if program:
                    card = self.env['gm.loyalty.card'].create({
                        'customer_id': partner.id,
                        'program_id': program.id,
                        'state': 'active',
                    })

        if card:
            points_earned = card.add_points(self.amount_total)
            if points_earned > 0:
                self.message_post(
                    body=f"🎉 Earned {points_earned:.2f} loyalty points from invoice payment. "
                         f"Loyalty Card: {card.card_number}."
                )
            self.write({'loyalty_points_processed': True})
