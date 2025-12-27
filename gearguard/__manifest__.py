# -*- coding: utf-8 -*-
{
    'name': 'GearGuard - Maintenance Management',
    'version': '17.0.1.0.0',
    'category': 'Maintenance',
    'summary': 'Ultimate Maintenance Tracker for Equipment, Teams, and Requests',
    'description': """
GearGuard - Ultimate Maintenance Tracker
=========================================

A comprehensive maintenance management system that seamlessly connects:
- Equipment (assets to be maintained)
- Teams (specialized technicians who fix things)
- Maintenance Requests (work orders with full workflow)

Features:
---------
* Equipment database with ownership tracking (department/employee)
* Multiple specialized maintenance teams
* Corrective (breakdown) and Preventive (routine) maintenance workflows
* Kanban board with drag-and-drop stage management
* Calendar view for scheduled maintenance
* Smart buttons for quick navigation
* Scrap workflow with automatic equipment status update
* Pivot and graph reports
* Role-based security (technicians vs managers)
    """,
    'author': 'GearGuard Team',
    'website': 'https://www.gearguard.com',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'mail',
    ],
    'data': [
        'security/security_groups.xml',
        'security/ir.model.access.csv',
        'data/sequence_data.xml',
        'data/stage_data.xml',
        'views/department_views.xml',
        'views/equipment_category_views.xml',
        'views/equipment_views.xml',
        'views/request_views.xml',
        'views/team_views.xml',
        'views/menu_views.xml',
    ],
    'demo': [
        'demo/demo_data.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
