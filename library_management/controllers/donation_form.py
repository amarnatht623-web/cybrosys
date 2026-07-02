from odoo import http
from odoo.http import request
import base64


class DonationForm(http.Controller):

    @http.route('/website/donation/form', type='http', auth='public', website=True)
    def customer_form(self, **kw):
        """Render the book donation form"""
        author_name = request.env['authors'].sudo().search([])
        book_status = request.env['books'].sudo().search([])
        return request.render('library_management.donation_form_customer', {
            'author_name': author_name,
            'book_status': book_status,
        })

    @http.route('/website/donation/create', type='http', auth='public', methods=['POST'], website=True, csrf=True)
    def create_customer(self, **post):
        """Handle form submission and create a new book donation record"""
        books_name = post.get('books_name')
        book_description = post.get('book_description')
        author_name = post.get('author_name')
        book_status = post.get('book_status')

        if not books_name:
            # If name is missing, redirect back to form with an error message
            return request.render('library_management.donation_form_customer', {
                'error': 'Book name is required!',
                'author_name': request.env['authors'].sudo().search([]),
            })

        vals = {
            'books_name': books_name,
            'book_description': book_description,
            'book_status': book_status,
        }

        # FIX: author_name from POST is the author ID (string); cast to int before assigning
        if author_name:
            try:
                vals['book_authors_id'] = int(author_name)
            except (ValueError, TypeError):
                pass

        # FIX: Handle uploaded book image if provided
        attachment_files = request.httprequest.files.getlist('book_image_att')
        if attachment_files:
            first_file = attachment_files[0]
            if first_file and first_file.filename:
                vals['image'] = base64.b64encode(first_file.read())

        request.env['books'].sudo().create(vals)
        return request.render('library_management.donation_success_template')
