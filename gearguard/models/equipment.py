# -*- coding: utf-8 -*-

from dateutil.relativedelta import relativedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class Equipment(models.Model):
    """Equipment - Central database of maintainable assets."""
    
    _name = 'gearguard.equipment'
    _description = 'Equipment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    name = fields.Char(
        string='Equipment Name',
        required=True,
        tracking=True,
        help='Descriptive name of the equipment'
    )
    
    serial_number = fields.Char(
        string='Serial Number',
        required=True,
        tracking=True,
        help='Unique identifier for this equipment'
    )
    
    category_id = fields.Many2one(
        comodel_name='gearguard.equipment.category',
        string='Category',
        tracking=True,
        help='Equipment category for classification'
    )
    
    purchase_date = fields.Date(
        string='Purchase Date',
        tracking=True,
        help='Date when equipment was purchased'
    )
    
    warranty_months = fields.Integer(
        string='Warranty (Months)',
        default=12,
        help='Warranty period in months from purchase date'
    )
    
    warranty_end_date = fields.Date(
        string='Warranty End Date',
        compute='_compute_warranty_end_date',
        store=True,
        help='Computed warranty expiration date'
    )
    
    location = fields.Char(
        string='Location',
        tracking=True,
        help='Physical location of this equipment (e.g., Building A, Floor 2, Room 201)'
    )
    
    # Ownership tracking - using local gearguard.department (no HR dependency)
    department_id = fields.Many2one(
        comodel_name='gearguard.department',
        string='Department',
        tracking=True,
        help='Department that owns this equipment'
    )
    
    owner_user_id = fields.Many2one(
        comodel_name='res.users',
        string='Owner',
        tracking=True,
        help='User who owns this equipment (e.g., laptop belongs to specific person)'
    )
    
    # Maintenance responsibility
    team_id = fields.Many2one(
        comodel_name='gearguard.team',
        string='Maintenance Team',
        required=True,
        tracking=True,
        help='Team responsible for maintaining this equipment'
    )
    
    default_technician_id = fields.Many2one(
        comodel_name='res.users',
        string='Default Technician',
        tracking=True,
        domain="[('id', 'in', team_member_ids)]",
        help='Default technician assigned for maintenance requests (must be a team member)'
    )
    
    team_member_ids = fields.Many2many(
        related='team_id.member_ids',
        string='Team Members',
        help='Technical field for domain filtering'
    )
    
    is_scrapped = fields.Boolean(
        string='Scrapped',
        default=False,
        tracking=True,
        help='Equipment has been scrapped and is no longer maintained'
    )
    
    # Smart button count
    maintenance_count = fields.Integer(
        string='Maintenance Requests',
        compute='_compute_maintenance_count',
        help='Number of maintenance requests for this equipment'
    )
    
    open_maintenance_count = fields.Integer(
        string='Open Requests',
        compute='_compute_maintenance_count',
        help='Number of open (not closed) maintenance requests'
    )
    
    active = fields.Boolean(
        string='Active',
        default=True,
        help='If unchecked, equipment will be hidden from regular searches'
    )
    
    notes = fields.Html(
        string='Notes',
        help='Additional notes about the equipment'
    )

    _sql_constraints = [
        ('serial_number_unique', 'UNIQUE(serial_number)', 
         'Serial number must be unique! Another equipment with this serial number already exists.')
    ]

    @api.depends('purchase_date', 'warranty_months')
    def _compute_warranty_end_date(self):
        """Compute warranty end date based on purchase date and warranty months."""
        for equipment in self:
            if equipment.purchase_date and equipment.warranty_months:
                equipment.warranty_end_date = equipment.purchase_date + relativedelta(
                    months=equipment.warranty_months
                )
            else:
                equipment.warranty_end_date = False

    def _compute_maintenance_count(self):
        """Compute maintenance request counts for smart button."""
        stage_obj = self.env['gearguard.request.stage']
        closed_stages = stage_obj.search([('is_closed', '=', True)])
        
        # All requests count
        all_data = self.env['gearguard.request'].read_group(
            domain=[('equipment_id', 'in', self.ids)],
            fields=['equipment_id'],
            groupby=['equipment_id']
        )
        all_count_map = {item['equipment_id'][0]: item['equipment_id_count'] for item in all_data}
        
        # Open requests count (not in closed stages)
        open_data = self.env['gearguard.request'].read_group(
            domain=[('equipment_id', 'in', self.ids), ('stage_id', 'not in', closed_stages.ids)],
            fields=['equipment_id'],
            groupby=['equipment_id']
        )
        open_count_map = {item['equipment_id'][0]: item['equipment_id_count'] for item in open_data}
        
        for equipment in self:
            equipment.maintenance_count = all_count_map.get(equipment.id, 0)
            equipment.open_maintenance_count = open_count_map.get(equipment.id, 0)

    @api.constrains('default_technician_id', 'team_id')
    def _check_default_technician_in_team(self):
        """Ensure default technician is a member of the assigned team."""
        for equipment in self:
            if equipment.default_technician_id and equipment.team_id:
                if equipment.default_technician_id not in equipment.team_id.member_ids:
                    raise ValidationError(_(
                        "Default technician '%(technician)s' must be a member of team '%(team)s'.",
                        technician=equipment.default_technician_id.name,
                        team=equipment.team_id.name
                    ))

    def action_view_maintenance_requests(self):
        """Open list of maintenance requests for this equipment."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Maintenance Requests'),
            'res_model': 'gearguard.request',
            'view_mode': 'tree,kanban,form,calendar',
            'domain': [('equipment_id', '=', self.id)],
            'context': {'default_equipment_id': self.id},
        }
