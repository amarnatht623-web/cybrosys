# -*- coding: utf-8 -*-
{
    'name': 'Vehicle Service Management',
    'version': '19.0.1.0.0',
    'summary': 'Manage complete car service center workflows',
    'description': """
        Vehicle Service Management System
        ==================================
        - Service Orders with full workflow (Draft → Inspection → In Progress → Completed → Delivered)
        - Service Lines (labour / items)
        - Spare Parts Lines with stock validation & deduction
        - Customer Payments
        - Invoice Generation (account.move)
        - QWeb PDF Reports
        - Email notification on Delivery
        - Role-based access: Advisor / Mechanic / Manager
        - Kanban view grouped by state
    """,
    'author': 'Custom Dev',
    'category': 'Services/Vehicle',
    'application': True,
    'depends': [
        'base',
        'mail',
        'hr',
        'account',
        'stock',
        'product',
        'contacts',
    ],
    'data': [
        # Security (load groups first, then rules, then access)
        'security/vehicle_service_groups.xml',
        'security/ir_rules.xml',
        'security/ir.model.access.csv',

        # Data
        'data/ir_sequence_data.xml',
        'data/email_template.xml',

        # Views
        'views/vehicle_service_order_views.xml',
        'views/vehicle_payment_views.xml',

        # Wizard (must load before menus so actions exist)
        'wizard/mechanic_report_wizard_views.xml',

        # Menus (depends on wizard actions)
        'views/vehicle_menus.xml',
        # Reports
        'report/ir_actions_report.xml',
        'report/vehicle_service_report.xml',
        'report/daily_summary_report.xml',
        'report/mechanic_report.xml',
    ],
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
