# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class MaintenanceRequest(models.Model):
    """Maintenance Request - Work orders for equipment maintenance."""
    
    _name = 'gearguard.request'
    _description = 'Maintenance Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    name = fields.Char(
        string='Reference',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('New'),
        help='Auto-generated request reference'
    )
    
    subject = fields.Char(
        string='Subject',
        required=True,
        tracking=True,
        help='Brief description of the issue (e.g., Leaking Oil, Screen Broken)'
    )
    
    description = fields.Html(
        string='Description',
        help='Detailed description of the maintenance issue'
    )
    
    request_type = fields.Selection(
        selection=[
            ('corrective', 'Corrective (Breakdown)'),
            ('preventive', 'Preventive (Routine Checkup)'),
        ],
        string='Request Type',
        required=True,
        default='corrective',
        tracking=True,
        help='Type of maintenance: Corrective for breakdowns, Preventive for scheduled checkups'
    )
    
    equipment_id = fields.Many2one(
        comodel_name='gearguard.equipment',
        string='Equipment',
        required=True,
        tracking=True,
        help='Equipment that requires maintenance'
    )
    
    # Related fields for search/group-by (stored for performance)
    equipment_department_id = fields.Many2one(
        related='equipment_id.department_id',
        string='Equipment Department',
        store=True,
        help='Department owning the equipment'
    )
    
    equipment_owner_id = fields.Many2one(
        related='equipment_id.owner_user_id',
        string='Equipment Owner',
        store=True,
        help='User owning the equipment'
    )
    
    category_id = fields.Many2one(
        comodel_name='gearguard.equipment.category',
        string='Equipment Category',
        tracking=True,
        help='Auto-filled from equipment'
    )
    
    team_id = fields.Many2one(
        comodel_name='gearguard.team',
        string='Maintenance Team',
        required=True,
        tracking=True,
        help='Team responsible for this request (auto-filled from equipment)'
    )
    
    technician_id = fields.Many2one(
        comodel_name='res.users',
        string='Assigned Technician',
        tracking=True,
        domain="[('id', 'in', team_member_ids)]",
        help='Technician assigned to handle this request (must be a team member)'
    )
    
    team_member_ids = fields.Many2many(
        related='team_id.member_ids',
        string='Team Members',
        help='Technical field for domain filtering'
    )
    
    stage_id = fields.Many2one(
        comodel_name='gearguard.request.stage',
        string='Stage',
        tracking=True,
        group_expand='_read_group_stage_ids',
        default=lambda self: self._get_default_stage(),
        copy=False,
        help='Current stage of the request'
    )
    
    scheduled_date = fields.Datetime(
        string='Scheduled Date',
        tracking=True,
        help='Planned date and time for maintenance work'
    )
    
    duration_hours = fields.Float(
        string='Duration (Hours)',
        tracking=True,
        help='Time spent on maintenance work'
    )
    
    priority = fields.Selection(
        selection=[
            ('0', 'Low'),
            ('1', 'Normal'),
            ('2', 'High'),
            ('3', 'Urgent'),
        ],
        string='Priority',
        default='1',
        tracking=True,
        help='Priority level of this request'
    )
    
    is_overdue = fields.Boolean(
        string='Overdue',
        compute='_compute_is_overdue',
        store=True,
        help='True if scheduled date has passed and request is not closed'
    )
    
    user_id = fields.Many2one(
        comodel_name='res.users',
        string='Created By',
        default=lambda self: self.env.user,
        readonly=True,
        help='User who created this request'
    )
    
    create_date = fields.Datetime(
        string='Created On',
        readonly=True
    )
    
    color = fields.Integer(
        string='Color Index',
        help='Kanban color'
    )

    @api.model
    def _get_default_stage(self):
        """Return the first stage as default."""
        return self.env['gearguard.request.stage'].search([], limit=1, order='sequence').id

    @api.model
    def _read_group_stage_ids(self, stages, domain, order):
        """Return all stages for kanban group_expand."""
        return self.env['gearguard.request.stage'].search([], order=order)

    @api.depends('scheduled_date', 'stage_id', 'stage_id.is_closed')
    def _compute_is_overdue(self):
        """Compute if request is overdue (past scheduled date and not closed)."""
        now = fields.Datetime.now()
        for request in self:
            if request.scheduled_date and not request.stage_id.is_closed:
                request.is_overdue = request.scheduled_date < now
            else:
                request.is_overdue = False

    @api.onchange('equipment_id')
    def _onchange_equipment_id(self):
        """Auto-fill fields when equipment is selected.
        
        Smart logic:
        - Always update team_id and category_id
        - Set technician_id only if empty or current technician not in new team
        - Warn if equipment is scrapped
        """
        if self.equipment_id:
            # Warn about scrapped equipment
            if self.equipment_id.is_scrapped:
                return {
                    'warning': {
                        'title': _("Scrapped Equipment"),
                        'message': _("This equipment has been marked as scrapped. "
                                   "Only managers should create requests for scrapped equipment."),
                    }
                }
            
            # Always update category and team
            self.category_id = self.equipment_id.category_id
            self.team_id = self.equipment_id.team_id
            
            # Set technician only if empty or not in new team
            new_team_members = self.equipment_id.team_id.member_ids
            if not self.technician_id or self.technician_id not in new_team_members:
                self.technician_id = self.equipment_id.default_technician_id

    @api.model_create_multi
    def create(self, vals_list):
        """Generate sequence for new requests and validate scrapped equipment."""
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('gearguard.request') or _('New')
        
        records = super().create(vals_list)
        
        # Validate scrapped equipment (only managers can create for scrapped)
        for record in records:
            if record.equipment_id.is_scrapped:
                if not self.env.user.has_group('gearguard.group_maintenance_manager'):
                    raise ValidationError(_(
                        "Cannot create maintenance request for scrapped equipment '%(equipment)s'. "
                        "Only managers can create requests for scrapped equipment.",
                        equipment=record.equipment_id.name
                    ))
        
        return records

    def write(self, vals):
        """Handle stage changes - scrap logic and validations."""
        # Check if changing equipment to scrapped one
        if 'equipment_id' in vals:
            equipment = self.env['gearguard.equipment'].browse(vals['equipment_id'])
            if equipment.is_scrapped:
                if not self.env.user.has_group('gearguard.group_maintenance_manager'):
                    raise ValidationError(_(
                        "Cannot assign scrapped equipment '%(equipment)s' to this request. "
                        "Only managers can work with scrapped equipment.",
                        equipment=equipment.name
                    ))
        
        result = super().write(vals)
        
        # Handle scrap stage transition
        if 'stage_id' in vals:
            stage = self.env['gearguard.request.stage'].browse(vals['stage_id'])
            if stage.is_scrap:
                for request in self:
                    if request.equipment_id and not request.equipment_id.is_scrapped:
                        request.equipment_id.write({'is_scrapped': True})
                        # Log message on equipment
                        request.equipment_id.message_post(
                            body=_("Equipment marked as scrapped due to maintenance request: %s", request.name),
                            message_type='notification'
                        )
                        # Log message on request
                        request.message_post(
                            body=_("Equipment '%s' has been marked as scrapped.", request.equipment_id.name),
                            message_type='notification'
                        )
        return result

    @api.constrains('stage_id', 'duration_hours')
    def _check_duration_for_repaired(self):
        """Ensure duration is set before marking as repaired (closed but not scrap)."""
        for request in self:
            if request.stage_id.is_closed and not request.stage_id.is_scrap:
                if not request.duration_hours or request.duration_hours <= 0:
                    raise ValidationError(_(
                        "Cannot mark request '%(request)s' as Repaired without specifying Duration (Hours) > 0.",
                        request=request.name
                    ))

    @api.constrains('technician_id', 'team_id')
    def _check_technician_in_team(self):
        """Ensure technician is a member of the assigned team (managers can bypass)."""
        for request in self:
            if request.technician_id and request.team_id:
                if request.technician_id not in request.team_id.member_ids:
                    # Allow managers to bypass this check
                    if not self.env.user.has_group('gearguard.group_maintenance_manager'):
                        raise ValidationError(_(
                            "Technician '%(technician)s' must be a member of team '%(team)s'. "
                            "Only managers can assign technicians outside their team.",
                            technician=request.technician_id.name,
                            team=request.team_id.name
                        ))

    def action_assign_to_me(self):
        """Assign the request to the current user."""
        self.ensure_one()
        current_user = self.env.user
        
        # Check if user is in the team or is a manager
        is_manager = current_user.has_group('gearguard.group_maintenance_manager')
        is_team_member = current_user in self.team_id.member_ids
        
        if not is_manager and not is_team_member:
            raise ValidationError(_(
                "You cannot assign this request to yourself because you are not a member of team '%s'. "
                "Contact a manager to add you to the team or reassign the request.",
                self.team_id.name
            ))
        
        self.technician_id = current_user
        
        # Move to In Progress if still in New stage
        new_stage = self.env['gearguard.request.stage'].search([('sequence', '=', 1)], limit=1)
        in_progress_stage = self.env['gearguard.request.stage'].search([('sequence', '=', 2)], limit=1)
        
        if self.stage_id == new_stage and in_progress_stage:
            self.stage_id = in_progress_stage
