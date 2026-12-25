{
    'name': 'Odoo hospital',
    'summary': '',
    'description': 'Hospital management: patients, doctors and interns, visits, '
                   'disease classifier, reports and role based access.',
    'author': 'Saenko Dmytro',
    'website': 'https://github.com/Timo4/my_odoo_module',
    'category': 'Customizations',
    'license': 'OPL-1',
    'version': '19.0.3.0.0',
    'images': ['static/description/banner.png'],
    'application': True,

    'depends': [
        'base',
        'mail',
        'web',
    ],

    'external_dependencies': {
        'python': [],
    },

     'data': [
        'security/hospital_groups.xml',      # 1. сначала группы
        'security/ir.model.access.csv',      # 2. потом ACL
        'security/hospital_rules.xml',       # 3. потом правила
        
        'data/hospital.disease.csv',
        'data/hospital.doctor.category.csv',
     
        'views/hospital_disease_views.xml',
        'views/hospital_visit_views.xml',
        'data/hospital_visit_actions.xml',
        'data/hospital_visit_cron.xml',
        'views/hospital_patient_views.xml',
        'views/hospital_doctor_views.xml',
        'views/hospital_doctor_category_views.xml',
        'views/hospital_doctor_history_views.xml',
        'views/hospital_menu.xml',
        
        'report/hospital_doctor_report.xml',
        
        'wizard/mass_reassign_doctor_wizard_views.xml',
        'wizard/visit_report_wizard_views.xml',
        'wizard/disease_report_wizard_views.xml',
       
    ],
    'demo': [
        'demo/res.users.csv',
        'demo/hospital.doctor.csv',
        'demo/hospital.patient.csv',
        'demo/hospital.doctor.history.csv',
        'demo/hospital.visit.csv',
    ],

    'installable': True,
    'auto_install': False,
    
}
