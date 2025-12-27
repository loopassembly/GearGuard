# -*- coding: utf-8 -*-

from odoo import models, fields


class RequestStage(models.Model):
    """Maintenance Request Stage for kanban workflow."""
    
    _name = 'gearguard.request.stage'
    _description = 'Maintenance Request Stage'
    _order = 'sequence, id'

    name = fields.Char(
        string='Stage Name',
        required=True,
        translate=True,
        help='Display name of the stage'
    )
    
    sequence = fields.Integer(
        string='Sequence',
        default=10,
        help='Used to order stages in kanban view'
    )
    
    fold = fields.Boolean(
        string='Folded in Kanban',
        default=False,
        help='If set, this stage will be folded by default in kanban view'
    )
    
    is_closed = fields.Boolean(
        string='Is Closed Stage',
        default=False,
        help='Requests in closed stages are considered done (used for overdue calculation)'
    )
    
    is_scrap = fields.Boolean(
        string='Is Scrap Stage',
        default=False,
        help='Moving a request to this stage will mark the equipment as scrapped'
    )
