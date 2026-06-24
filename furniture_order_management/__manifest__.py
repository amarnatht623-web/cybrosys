{
    'name': 'Furniture Order Management',
    'depends': ['base','contacts'],
    'version':'1.0',
    'application': True,
    'data': [
        'views/furniture_inquries_views.xml',
        'views/furniture_manufacturing_views.xml',
        'data\ir_sequence_data.xml',
        'views/furniture_delivery_views.xml',
        'views/furniture_inquries_lines_views.xml',
        'security/ir.model.access.csv',
        'views/furniture_menu.xml',
    ]
}
