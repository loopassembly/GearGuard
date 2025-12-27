# -*- coding: utf-8 -*-

from odoo import models, fields


class MaintenanceTeam(models.Model):
    """Maintenance Team - groups of specialized technicians."""
    
    _name = 'gearguard.team'
    _description = 'Maintenance Team'
    _order = 'name'

    name = fields.Char(
        string='Team Name',
        required=True,
        help='Name of the maintenance team (e.g., Mechanics, Electricians, IT Support)'
    )
    
    member_ids = fields.Many2many(
        comodel_name='res.users',
        relation='gearguard_team_user_rel',
        column1='team_id',
        column2='user_id',
        string='Team Members',
        help='Technicians who are part of this team'
    )
    
    equipment_count = fields.Integer(
        string='Equipment Count',
        compute='_compute_equipment_count',
        help='Number of equipment items assigned to this team'
    )
    
    request_count = fields.Integer(
        string='Open Requests',
        compute='_compute_request_count',
        help='Number of open maintenance requests for this team'
    )

    def _compute_equipment_count(self):
        """Compute number of equipment items per team."""
        equipment_data = self.env['gearguard.equipment'].read_group(
            domain=[('team_id', 'in', self.ids)],
            fields=['team_id'],
            groupby=['team_id']
        )
        count_map = {item['team_id'][0]: item['team_id_count'] for item in equipment_data}
        for team in self:
            team.equipment_count = count_map.get(team.id, 0)

    def _compute_request_count(self):
        """Compute number of open requests per team."""
        stage_obj = self.env['gearguard.request.stage']
        closed_stages = stage_obj.search([('is_closed', '=', True)])
        
        request_data = self.env['gearguard.request'].read_group(
            domain=[('team_id', 'in', self.ids), ('stage_id', 'not in', closed_stages.ids)],
            fields=['team_id'],
            groupby=['team_id']
        )
        count_map = {item['team_id'][0]: item['team_id_count'] for item in request_data}
        for team in self:
            team.request_count = count_map.get(team.id, 0)
