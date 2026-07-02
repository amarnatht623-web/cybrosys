# -*- coding: utf-8 -*-
{
    'name': 'Customer Loyalty Management',
    'version': '19.0.1.0.0',
    'summary': 'Manage customer loyalty programs and reward cards',
    'description': """
        Customer Loyalty Management
        ============================
        - Define Loyalty Programs with point rules and expiry
        - Issue Loyalty Cards to customers
    """,
    'author': 'Custom Dev',
    'category': 'Sales/Loyalty',
    'application': True,
    'depends': ['base', 'mail', 'contacts', 'sale', 'account'],
    'data': [
        # Security
        'security/loyalty_groups.xml',
        'security/ir.model.access.csv',

        # Data
        'data/ir_sequence_data.xml',

        # Views
        'views/gm_loyalty_program_views.xml',
        'views/gm_loyalty_card_views.xml',
        'views/loyalty_transaction_views.xml',
        'views/loyalty_menus.xml',
    ],
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
