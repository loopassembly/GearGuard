# -*- coding: utf-8 -*-

from odoo import models, fields


class EquipmentCategory(models.Model):
    """Equipment Category for grouping and classification."""
    
    _name = 'gearguard.equipment.category'
    _description = 'Equipment Category'
    _order = 'name'

    name = fields.Char(
        string='Category Name',
        required=True,
        help='Name of the equipment category (e.g., Machinery, Electronics, Vehicles)'
    )
    
    equipment_count = fields.Integer(
        string='Equipment Count',
        compute='_compute_equipment_count',
        help='Number of equipment items in this category'
    )

    def _compute_equipment_count(self):
        """Compute number of equipment items per category."""
        equipment_data = self.env['gearguard.equipment'].read_group(
            domain=[('category_id', 'in', self.ids)],
            fields=['category_id'],
            groupby=['category_id']
        )
        count_map = {item['category_id'][0]: item['category_id_count'] for item in equipment_data}
        for category in self:
            category.equipment_count = count_map.get(category.id, 0)
