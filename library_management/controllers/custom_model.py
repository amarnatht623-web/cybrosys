from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager


class CustomModel(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        """FIX: Restored method to populate donation_count on the portal home page.
        Without this, the 'My Donations' link on the portal shows no count."""
        values = super()._prepare_home_portal_values(counters)
        if 'donation_count' in counters:
            values['donation_count'] = request.env['books'].sudo().search_count([
                ('create_uid', '=', request.env.user.id)
            ])
        return values

    @http.route(['/my/donations'], type='http', auth='user', website=True)
    def portal_my_donations(self, **kw):
        books = request.env['books'].sudo().search([
            ('create_uid', '=', request.env.user.id)
        ])
        return request.render(
            'library_management.portal_my_donations',
            {'books': books}
        )

    @http.route(['/my/donations/<int:book_id>'], type='http', auth='user', website=True)
    def portal_donation_detail(self, book_id, **kw):
        book = request.env['books'].sudo().browse(book_id)
        # FIX: Check that the book exists and belongs to the current user before rendering
        if not book.exists() or book.create_uid.id != request.env.user.id:
            return request.not_found()
        return request.render(
            'library_management.portal_donation_detail',
            {'book': book}
        )
