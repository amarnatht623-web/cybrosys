from urllib import request
from odoo import http
from odoo.http import request


class LibrarySnippet(http.Controller):
    @http.route(['/c'], type="json", auth="public", website=True, methods=['POST'])
    def book_details(self):
        books = http.request.env['books'].search_read(
             ['books_name', 'image', 'id'],
            order='create_date desc')
        values = {
            'categories':books
        }
        return values