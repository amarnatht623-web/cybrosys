# -*- coding: utf-8 -*-
from odoo import fields, models, api
from odoo.exceptions import ValidationError


class GmLoyaltyCardRedeemWizard(models.TransientModel):
    _name = 'gm.loyalty.card.redeem.wizard'
    _description = 'Redeem Loyalty Points Wizard'

    card_id = fields.Many2one(
        'gm.loyalty.card',
        string='Loyalty Card',
        required=True,
        default=lambda self: self.env.context.get('active_id'),
    )
    available_points = fields.Float(
        related='card_id.available_points',
        string='Available Points',
        readonly=True,
    )
    points_to_redeem = fields.Float(
        string='Points to Redeem',
        required=True,
    )
    remarks = fields.Text(
        string='Remarks/Reason',
    )

    @api.constrains('points_to_redeem')
    def _check_points(self):
        for rec in self:
            if rec.points_to_redeem <= 0:
                raise ValidationError("Points to redeem must be greater than zero.")
            if rec.points_to_redeem > rec.available_points:
                raise ValidationError(
                    f"Insufficient points. Available: {rec.available_points:.2f}, "
                    f"Requested: {rec.points_to_redeem:.2f}."
                )

    def action_redeem(self):
        self.ensure_one()
        card = self.card_id
        # Call the core redeem method
        success = card.redeem_points(self.points_to_redeem)
        if success:
            # Create a confirmed transaction record
            self.env['gm.loyalty.transaction'].create({
                'card_id': card.id,
                'customer_id': card.customer_id.id,
                'transaction_type': 'redeem',
                'points': self.points_to_redeem,
                'remarks': self.remarks,
                'state': 'confirmed',
                'company_id': card.company_id.id or self.env.company.id,
            })
        return {'type': 'ir.actions.act_window_close'}
