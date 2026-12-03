{
    'name': 'Odoo hospital',
    'summary': '',
    'author': 'Saenko Dmytro',
    'category': 'Customizations',
    'license': 'OPL-1',
    'version': '19.0.2.1.0',

    'depends': [
        'base',
    ],

    'external_dependencies': {
        'python': [],
    },

     'data': [
        'data/hospital.disease.csv',

        'security/ir.model.access.csv',
        
        'views/hospital_views.xml',
        'views/hospital_menu.xml',
       
    ],
    'demo': [],

    'installable': True,
    'auto_install': False,
    
}
