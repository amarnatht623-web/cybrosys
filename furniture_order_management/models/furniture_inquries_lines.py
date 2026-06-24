from odoo import models,fields

class FurnitureInquriesLines(models.Model):
    _name='furniture.inquries.lines'
    _description='furniture inquries lines'

    inquiry_id = fields.Many2one(
        'furniture.inquries'
    )
    product_name = fields.Char()
    furniture_type = fields.Selection([
        ('chair', 'Chair'),
        ('table', 'Table'),
        ('cupboard', 'Cupboard'),
        ('sofa', 'Sofa'),
        ('bed', 'Bed'),
    ])
    quantity = fields.Integer()
    length = fields.Float()
    width = fields.Float()
    height = fields.Float()
    unit_price = fields.Float()
    subtotal = fields.Float()
