from odoo import fields,models,api,_

class furniture_inquries(models.Model):
    _name = 'furniture.inquries'
    _rec_name = 'customer_id'

    inquery_number = fields.Char(string="InQuries", default=lambda self: _('New'),copy=False,readonly=True)
    customer_id = fields.Many2one('res.partner',string="Customer")
    phone_no = fields.Char(string="Phone Number",related='customer_id.phone')
    email= fields.Char(string="Email",related='customer_id.email')
    inquery_date = fields.Datetime(string="InQuries Date")
    expected_date = fields.Datetime(string="Expected Date")
    notes = fields.Text(string="Notes")
    state = fields.Selection([('Draft','Draft'),('Quotation Sent','Quotation Sent'),('Confirmed','Confirmed'),('Cancelled','Cancelled')],string="State")
    line_ids = fields.One2many(
        'furniture.inquries.lines',
        'inquiry_id',
        string='Lines'
    )

    @api.model_create_multi
    def create(self, vals_list):
        '''sequence number generation'''
        for vals in vals_list:
            if vals.get('inquery_number', _("New")) == _("New"):
                vals['inquery_number'] = self.env['ir.sequence'].next_by_code(
                    'furniture.inquries')
        return super().create(vals_list)

    def send_quotation(self):
        print('j')

    def confirm_order(self):
        print('j')

    def cancel_order(self):
        print('j')
