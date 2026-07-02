# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import ValidationError
from odoo.orm.decorators import readonly


class BookCheckoutWizard(models.TransientModel):
    '''all functions and fields related to BookCheckoutWizard'''
    _name = 'book.checkout.wizard'
    _description = 'book checkout wizard'

    recommend_ids = fields.Many2many('books', string="recommend books", domain=[('book_status', '=', 'Available')])
    name_book_id = fields.Many2one('checkout', string="book name")

    def _set_books_unavailable(self):
        '''Mark recommended books as Unavailable after adding to checkout'''
        self.recommend_ids.book_status = "Unavailable"

    def Confirm_orders(self):
        book_len_wiz = len(self.recommend_ids.mapped('books_name'))

        book_max_count = self.name_book_id.diff_book
        if book_len_wiz <= book_max_count:
            for record in self:
                checkout = record.name_book_id
                lines = []
                # FIX: Track added book IDs in a set to properly detect duplicates
                added_book_ids = set()
                for book in record.recommend_ids:
                    if book.id not in added_book_ids:
                        lines.append(fields.Command.create({'books_id': book.id}))
                        added_book_ids.add(book.id)
                checkout.write({
                    'book_name_ids': lines,
                })
            # FIX: Use renamed method _set_books_unavailable
            self._set_books_unavailable()
        else:
            raise ValidationError(f"Books must be less than {book_max_count}")
