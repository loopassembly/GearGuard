# -*- coding: utf-8 -*-

from odoo import models, fields


class Department(models.Model):
    """Lightweight department model for equipment ownership tracking.
    
    This replaces dependency on hr.department so the module works
    without HR installed.
    """
    
    _name = 'gearguard.department'
    _description = 'Department'
    _order = 'name'

    name = fields.Char(
        string='Department Name',
        required=True,
        help='Name of the department (e.g., Production, Administration, IT)'
    )
    
    equipment_count = fields.Integer(
        string='Equipment Count',
        compute='_compute_equipment_count',
        help='Number of equipment items in this department'
    )

    def _compute_equipment_count(self):
        """Compute number of equipment items per department."""
        equipment_data = self.env['gearguard.equipment'].read_group(
            domain=[('department_id', 'in', self.ids)],
            fields=['department_id'],
            groupby=['department_id']
        )
        count_map = {item['department_id'][0]: item['department_id_count'] for item in equipment_data}
        for dept in self:
            dept.equipment_count = count_map.get(dept.id, 0)
