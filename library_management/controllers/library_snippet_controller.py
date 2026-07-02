from odoo import http
from odoo.http import request


class LibrarySnippetController(http.Controller):
    """
    Controller for the Library Books website snippet
    and the public book catalog page at /library/books.
    """

    _BOOKS_PER_PAGE = 12

    @http.route('/library/books', type='http', auth='public', website=True, sitemap=True)
    def library_books_catalog(self, search='', status='', page=1, **kw):
        """
        Public book catalog page — supports search, status filter, and pagination.
        Routes:
          /library/books                  — all books
          /library/books?search=harry     — search by title / author
          /library/books?status=Available — filter by status
          /library/books?page=2           — pagination
        """
        Books = request.env['books'].sudo()

        # ── Build domain ──────────────────────────────────────────────
        domain = []
        if search:
            domain += ['|',
                       ('books_name', 'ilike', search),
                       ('book_authors_id.name', 'ilike', search)]
        if status:
            domain += [('book_status', '=', status)]

        # ── Counts & pagination ───────────────────────────────────────
        total_count = Books.search_count(domain)
        pager = request.website.pager(
            url='/library/books',
            url_args={'search': search, 'status': status},
            total=total_count,
            page=int(page),
            step=self._BOOKS_PER_PAGE,
        )

        books = Books.search(
            domain,
            limit=self._BOOKS_PER_PAGE,
            offset=pager['offset'],
            order='books_name asc',
        )

        return request.render('library_management.library_books_catalog_page', {
            'books': books,
            'search': search,
            'status_filter': status,
            'total_count': total_count,
            'pager': pager,
        })
