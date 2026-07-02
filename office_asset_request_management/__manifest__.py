
{
    'name':'office asset request',
    'version' : '19.0.1.0.0',
    'description' : "office assets",
    'depends': ['base', 'hr'],
    'application' : True,
    'data': [
        'security/res_groups.xml',
        'security/ir.model.access.csv',
        'views/office_asset.xml',
        'views/office_asset_request.xml',
        'data/ir_sequence_data.xml',
        'views/office_asset_requuest_menu.xml',
    ]

}

