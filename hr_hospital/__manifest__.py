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
        'data/hospital.doctor.category.csv',
     
        'security/ir.model.access.csv',
        
        'views/hospital_views.xml',
        'views/hospital_menu.xml',
        
        'wizard/wizard_views.xml',
       
    ],
    'demo': [
        'data/hospital.doctor.history.csv',
        'data/hospital.visit.csv',
    ],

    'installable': True,
    'auto_install': False,
    
}
