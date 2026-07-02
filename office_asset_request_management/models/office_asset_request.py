from odoo import fields,models,api
from odoo.exceptions import ValidationError


class OfficeAssetRequest(models.Model):
    _name= 'office.asset.request'
    _description = 'Office Asset Request'

    name = fields.Char(default='New',copy=False,readonly=True)
    employee_id = fields.Many2one('hr.employee',string='Employee')
    department_id = fields.Many2one('hr.department',string='Department')
    request_date = fields.Date()
    state = fields.Selection([('draft','Draft'),('submitted','Submitted'),('approved','Approved'),('rejected','Rejected'),('issued','Issued')],default='draft')
    line_ids = fields.One2many(
        'office.asset.request.line',
        'request_id',
        string='Asset Lines',
    )

    def confirm_submit(self):
        self.state = 'submitted'

    def confirm_approve(self):
        for line in self.line_ids:
            if line.asset_id.quantity_available < line.quantity:
                raise ValidationError('Not enough stock available.')
        self.state = 'approved'
        print('confirm approve')

    def confirm_reject(self):
        print('confirm reject')
        self.state = 'rejected'

    def confirm_issue(self):
        for line in self.line_ids:
            line.asset_id.quantity_available -= line.quantity
            if  line.asset_id.quantity_available ==0:
                line.asset_id.state = 'out of stock'
        self.state = 'issued'

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('office.asset.request')
                print(vals['name'])
        return super().create(vals_list)