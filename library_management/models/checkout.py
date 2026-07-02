# -*- coding: utf-8 -*-
import warnings

from odoo import fields, models, api, _
from datetime import timedelta, date
from dateutil.relativedelta import relativedelta
from odoo.exceptions import ValidationError


class CheckOut(models.Model):
    '''All the fields and functions related to checkOut'''
    _name = 'checkout'
    _rec_name = 'partner_id'
    _description = 'Checkout'

    partner_id = fields.Many2one("res.partner", string="Customer", required=True)
    # user_id = fields.Many2one('res.users',string="user")
    phone_no = fields.Char(related="partner_id.phone", readonly=False)
    partner_late_count = fields.Integer(related="partner_id.late_return")
    reference_id = fields.Char("reference", default=lambda self: _('New'),
                          copy=False, readonly=True)
    book_name_ids = fields.One2many('book.line', string="book name", inverse_name="book_line_id", required=True)
    issued_date = fields.Datetime()
    due_date = fields.Datetime()
    return_date = fields.Datetime()
    days_reminder = fields.Date()
    maximum_late_returns = fields.Integer(string="max late returns", default=lambda self: int(self.env['ir.config_parameter'].get_param('checkout.maximum_late_returns') or 0))
    is_late_return = fields.Boolean()
    status = fields.Selection(selection=[
        ('Draft', 'Draft'),
        ('Checked out', 'Checked out'),
        ('Returned', 'Returned'),
        ('Overdue', 'Overdue'),
        ('Cancel', 'Cancel')
    ], string='Status', required=True, copy=False,
        tracking=True, default='Draft')
    penalty = fields.Char(string="penalty", compute='penalty_calc')
    diff_book = fields.Integer()
    invoice_id = fields.Many2one('account.move', string="invoice")
    payment_status = fields.Selection(related="invoice_id.payment_state")
    invoice_count = fields.Integer(compute="compute_invoice_count")
    # FIX: Added product_id Many2one field linking to product.product
    product_id = fields.Many2one('product.product', string="Product")

    def create_invoice(self):
        '''create invoice'''
        for record in self:
            # FIX: Re-initialize lines_for_invoice per record to avoid accumulating lines across records
            lines_for_invoice = []
            for book_line in record.book_name_ids:
                invoice_lines1 = fields.Command.create({
                    'product_id': book_line.books_id.book_name_res.id,
                    'price_unit': book_line.sales_price,
                })
                lines_for_invoice.append(invoice_lines1)

            invoice_lines2 = fields.Command.create({
                'product_id': self.env.ref('library_management.consu_penalty_011').id,
                'price_unit': record.penalty
            })
            lines_for_invoice.append(invoice_lines2)

            invoice = self.env['account.move'].create({
                'ref': record.id,   # FIX: Use record.id instead of self.id
                'move_type': 'out_invoice',
                'partner_id': record.partner_id.id,
                'invoice_line_ids': lines_for_invoice,
            })
            record.invoice_id = invoice  # FIX: Use record.invoice_id instead of self.invoice_id

        return {
            'name': 'Invoice',
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'view_mode': 'form',
            'view_type': 'form',
            'target': 'current',
            'res_id': invoice.id
        }

    def _set_books_unavailable(self):
        '''Mark all checked-out books as Unavailable'''
        # FIX: Renamed from _book_available (inverted name), removed incorrect @api.depends
        self.book_name_ids.books_id.book_status = 'Unavailable'

    def _set_books_available(self):
        '''Mark all returned/cancelled books as Available'''
        # FIX: Renamed from _book_unavailable (inverted name), removed incorrect @api.depends
        self.book_name_ids.books_id.book_status = 'Available'

    @api.depends('invoice_id')
    def compute_invoice_count(self):
        '''compute total count of checkout '''
        for record in self:
            record.invoice_count = self.env['account.move'].search_count(
                [('ref', '=', record.id)])

    def action_view_invoice_history(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "account.move",
            "name": "overdue history",
            "views": [[False, "list"], [False, "form"]],
            "domain": [('ref', '=', self.id)],
        }

    def action_send_mail(self):
        '''email'''
        # FIX: Loop over self instead of self.search([]) to avoid emailing all customers
        for record in self:
            template = self.env.ref('library_management.email_template_name')
            email_values = {'email_from': self.env.user.email}
            template.send_mail(record.id, force_send=True, email_values=email_values)

    def _send_overdue_mail(self):
        """
        Automated cron method: marks overdue checkouts as 'Overdue' and sends reminder emails.
        """
        # FIX: Define records via search with proper domain; also update status to 'Overdue'
        records = self.search([
            ('due_date', '<', fields.Datetime.now()),
            ('status', '=', 'Checked out'),
        ])
        for record in records:
            record.write({'status': 'Overdue'})
            record.action_send_mail()

    def reminder_send_mail(self):
        '''email'''
        # FIX: Loop over self instead of self.search([]) to avoid emailing all customers
        for record in self:
            template = self.env.ref('library_management.email_template_name1')
            email_values = {'email_from': self.env.user.email}
            template.send_mail(record.id, force_send=True, email_values=email_values)

    def _reminder_days_mail(self):
        # FIX: Search only records whose reminder date is today
        records = self.search([('days_reminder', '=', date.today())])
        for record in records:
            record.reminder_send_mail()

    def _get_book_recommendation(self):
        '''Provide book recommendations when a member borrows or returns a book. Suggestions can be based on the author, genre, or popular books borrowed by others.'''
        books = self.book_name_ids.mapped('books_id')
        author = self.book_name_ids.mapped('books_author')
        genres = self.book_name_ids.mapped('books_genres')
        author_book = self.env['books'].search([('book_authors_id', 'in', author), ('book_status', '=', 'Available'), ('id', 'not in', books.ids)])
        book_genres = self.env['books'].search([('book_genre_ids', 'in', genres), ('book_status', '=', 'Available'), ('id', 'not in', books.ids)])
        popular_book = self.env['books'].search([('id', 'not in', books.ids), ('book_status', '=', 'Available')], order='book_count desc', limit=1)
        recommend_book = (author_book | book_genres | popular_book)
        return recommend_book.ids

    def book_confirm(self):
        '''Automatically set the checkout date, calculate the due date, and mark the book as unavailable.'''
        self.ensure_one()
        if not self.book_name_ids:
            raise ValidationError("Please add at least one book before confirming.")

        book_len = len(self.book_name_ids)
        res = self.partner_id.book_max
        # FIX: Use < (strictly less-than); member is blocked only when late_count EXCEEDS the max
        if self.partner_late_count < self.maximum_late_returns:
            # FIX: Use < (strictly less-than); member must borrow fewer than max, not equal
            if book_len < res:
                book_diff = res - book_len
                reminder_days = self.env['ir.config_parameter'].get_param('checkout.days_reminder')
                borrow_days = self.env['ir.config_parameter'].get_param('checkout.due_date')
                issued = fields.Datetime.now()
                # Safeguard against None/False config params using sensible default values
                due = issued + timedelta(days=int(borrow_days or 14))
                reminder = due - timedelta(days=int(reminder_days or 2))
                self.write({
                    'status': "Checked out",
                    'issued_date': issued,
                    'due_date': due,
                    'days_reminder': reminder,
                    'diff_book': book_diff
                })
                self._set_books_unavailable()
                self.action_send_mail()
                return {
                    'type': 'ir.actions.act_window',
                    'name': 'recommendation',
                    'res_model': 'book.checkout.wizard',
                    'view_mode': 'form',
                    'target': 'new',
                    'context': {
                        'default_recommend_ids': self._get_book_recommendation(),
                        'default_name_book_id': self.id
                    }
                }
            else:
                raise ValidationError(f"Number of borrowed books must be less than {res}")
        else:
            raise ValidationError("Member has reached their maximum late return limit")

    @api.depends('due_date', 'return_date')
    def penalty_calc(self):
        '''penalty calculation'''
        # Fetch config param once outside the loop for efficiency
        penalty_hour = int(self.env['ir.config_parameter'].sudo().get_param('checkout.penalty') or 0)
        for record in self:
            # Check both return_date and due_date are set (not False) before comparing
            if record.return_date and record.due_date:
                if record.return_date > record.due_date:
                    diff = relativedelta(record.return_date, record.due_date)
                    # FIX: relativedelta.hours only gives the hours component, not total hours.
                    # Total late hours = days * 24 + hours
                    total_hours_late = diff.days * 24 + diff.hours
                    record.penalty = str(total_hours_late * penalty_hour)
                else:
                    record.penalty = '0'
            else:
                record.penalty = '0'

    @api.model_create_multi
    def create(self, vals_list):
        '''sequence number generation'''
        for vals in vals_list:
            if vals.get('reference_id', _("New")) == _("New"):
                vals['reference_id'] = self.env['ir.sequence'].next_by_code(
                    'checkout')
        return super().create(vals_list)

    def book_cancel(self):
        '''after click cancel button status is changed to Cancel'''
        self.write({
            'status': 'Cancel'
        })
        # FIX: Was calling _book_available() which marks books Unavailable; now correctly marks Available
        self._set_books_available()

    def book_return(self):
        '''after click return button status is changed to return'''
        for record in self:
            now = fields.Datetime.now()
            record.write({
                'status': 'Returned',
                'return_date': now,
            })
            # FIX: Compare captured 'now' against due_date directly to avoid
            # a timing race where record.return_date might not reflect the write yet
            if record.due_date and now > record.due_date:
                record.write({'is_late_return': True})
            # Mark book as Available on return
            record._set_books_available()
