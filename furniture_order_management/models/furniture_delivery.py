from odoo import models, fields,api,_

class FurnitureDelivery(models.Model):
    _name = 'furniture.delivery'
    _description = 'Furniture Delivery'
    _rec_name = 'delivery_number'

    delivery_number = fields.Char(
        string='Delivery Number',
        copy=False,
        default=lambda self: _('New')
    )
    manufacturing_id = fields.Many2one(
        'furniture.manufacturing',
        string='Manufacturing Request'
    )
    customer_id = fields.Many2one(
        'res.partner',
        string='Customer'
    )
    delivery_address = fields.Text(
        string='Delivery Address'
    )
    driver = fields.Char(
        string='Driver'
    )

    vehicle_number = fields.Char(
        string='Vehicle Number'
    )

    delivery_date = fields.Date(
        string='Delivery Date'
    )

    state = fields.Selection([
        ('ready', 'Ready'),
        ('out_for_delivery', 'Out for Delivery'),
        ('delivered', 'Delivered')
    ], default='ready')

    @api.model_create_multi
    def create(self, vals_list):
        '''sequence number generation'''
        for vals in vals_list:
            if vals.get('delivery_number', _("New")) == _("New"):
                vals['delivery_number'] = self.env['ir.sequence'].next_by_code(
                    'furniture.delivery')
        return super().create(vals_list)
