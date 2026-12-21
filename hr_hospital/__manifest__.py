{
    'name': 'Odoo hospital',
    'summary': '',
    'author': 'Saenko Dmytro',
    'category': 'Customizations',
    'license': 'OPL-1',
    'version': '19.0.2.1.0',

    'depends': [
        'base',
        'mail',
        'web',
    ],

    'external_dependencies': {
        'python': [],
    },

     'data': [
        'data/hospital.disease.csv',
        'data/hospital.doctor.category.csv',
     
        'security/ir.model.access.csv',
        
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
        'data/hospital.doctor.history.csv',
        'data/hospital.visit.csv',
        'data/hospital.doctor.csv',
    ],

    'installable': True,
    'auto_install': False,
    
}
