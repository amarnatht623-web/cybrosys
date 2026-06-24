
from odoo import models, fields,api,_

class FurnitureManufacturing(models.Model):
    _name = 'furniture.manufacturing'
    _description = 'Furniture Manufacturing Request'
    _rec_name = 'inquiry_id'

    reference_number = fields.Char(
        string='Reference Number',
        readonly=True,
        copy=False,
        default=lambda self: _('New')
    )

    inquiry_id = fields.Many2one(
        'furniture.inquries',
        string='Inquiry'
    )

    customer_id = fields.Many2one(
        'res.partner',
        string='Customer'
    )

    required_date = fields.Date(
        string='Required Date'
    )

    assigned_supervisor = fields.Many2one(
        'res.users',
        string='Assigned Supervisor'
    )

    status = fields.Selection([
        ('new', 'New'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed')
    ], default='new')

    product_details = fields.Text(
        string='Product Details'
    )

    @api.model_create_multi
    def create(self, vals_list):
        '''sequence number generation'''
        for vals in vals_list:
            if vals.get('reference_number', _("New")) == _("New"):
                vals['reference_number'] = self.env['ir.sequence'].next_by_code(
                    'furniture.manufacturing')
        return super().create(vals_list)
