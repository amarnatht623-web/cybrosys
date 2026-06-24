# -- coding: utf-8 --
{
   'name': 'Portal Website',
   'version': '19.0.1.0.0',
   'summary': 'A module to create a website for property management.',
   'author': 'odoo_basics',
   'website': 'https://www.website.com',
   'category': 'Website',
   'depends': [
       'base','website','library_management',
   ],
    'data': [
        'views/snipppet/snippet_views.xml',

    ],
    'assets': {
        'web.assets_frontend': [
            'library_management_website\static\src\js\website_snippet.js',
            'library_management_website\static\src/xml\snippet.xml',
        ],
},
   'installable': True,
   'application': False,
   'auto_install': False,
}