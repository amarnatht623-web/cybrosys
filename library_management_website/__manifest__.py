{
    'name': 'Library Management Website',
    'version': '19.0.1.0.0',
    'category': 'Website',
    'summary': 'Dynamic Library Website Snippet',
    'depends': [
        'website',
        'library_management',
    ],
    'data': [
        'views/book_snippet.xml',
    ],

    'assets': {
        'web.assets_frontend': [
            'library_management_website/static/src/js/book_snippet.js',
        ],
    },

    'installable': True,
}