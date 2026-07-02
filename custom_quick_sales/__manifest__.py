{
    'name': 'custom quick sale',
    'depends': ['base','product','stock','account'],
    'version':'1.0',
    'application': True,
    'data': [
           'views\custom_order_views.xml',
           'security\ir.model.access.csv',
           'views\custom_sales_menu.xml'
    ]
}