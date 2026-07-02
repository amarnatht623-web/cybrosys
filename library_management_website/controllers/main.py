from odoo import http
from odoo.http import request


class LibrarySnippet(http.Controller):

    @http.route('/library/books', type='json', auth='public', website=True)
    def get_books(self):
        books = request.env['books'].sudo().search([])

        data = []

        for book in books:
            data.append({
                'id': book.id,
                'name': book.books_name,
                'author': book.book_authors_id.name if book.book_authors_id else '',
                'price': book.sales_price,
                'status': book.book_status,
                'image': f'/web/image/books/{book.id}/image',
            })

        return data