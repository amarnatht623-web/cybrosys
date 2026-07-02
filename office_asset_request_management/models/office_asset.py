from odoo import fields, models, api

class OfficeAsset(models.Model):
    _name = 'office.asset'
    _description = 'Office Asset'

    name =  fields.Char(required=True)
    asset_code = fields.Char(default='New',readonly=True,copy=False)
    category = fields.Selection([('laptop','Laptop'),('mouse','Mouse'),('keyboard','Keyboard'),('monitor','Monitor'),('headset','Headset')],required=True)
    quantity_available = fields.Integer()
    purchase_date = fields.Date()
    cost = fields.Float(required=True)
    state = fields.Selection([('available','Available'),('out of stock','Out of Stock')])

    request_count = fields.Integer(
        string='Requests',
        compute='_compute_request_count',
    )

    def _compute_request_count(self):
        RequestLine = self.env['office.asset.request.line']
        for asset in self:
            asset.request_count = RequestLine.search_count([('asset_id', '=', asset.id)])

    def action_view_requests(self):
        self.ensure_one()
        lines = self.env['office.asset.request.line'].search([('asset_id', '=', self.id)])
        request_ids = lines.mapped('request_id').ids
        return {
            'type': 'ir.actions.act_window',
            'name': 'Asset Requests',
            'res_model': 'office.asset.request',
            'view_mode': 'list,form',
            'domain': [('id', 'in', request_ids)],
            'context': {'default_asset_id': self.id},
        }

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('asset_code', 'New') == 'New':
                vals['asset_code'] = self.env['ir.sequence'].next_by_code('office.asset')
                print(vals['asset_code'])
        return super().create(vals_list)

