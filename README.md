# GearGuard - Equipment Maintenance Management

A comprehensive Odoo 17 module for tracking equipment maintenance, managing maintenance teams, and handling maintenance requests.

## Features

- **Equipment Management**: Track all company assets with purchase dates, warranty info, and location
- **Maintenance Teams**: Organize technicians into specialized teams
- **Maintenance Requests**: Handle corrective and preventive maintenance with a Kanban workflow
- **Smart Automation**: Auto-assign teams and technicians, scrap workflow
- **Reports & Analytics**: Pivot tables and graphs for maintenance analysis
- **Calendar View**: Schedule and visualize planned maintenance

## Installation

1. Clone this repository into your Odoo addons directory:
   ```bash
   git clone https://github.com/loopassembly/GearGuard.git
   ```

2. Update the Odoo addons path in your configuration

3. Restart Odoo and update the apps list

4. Install "GearGuard - Maintenance Management" from the Apps menu

## Docker Setup

```bash
docker-compose up -d
```

Access Odoo at: http://localhost:8069

## Module Structure

```
gearguard/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── equipment.py          # Equipment/asset tracking
│   ├── equipment_category.py # Equipment categories
│   ├── team.py               # Maintenance teams
│   ├── department.py         # Departments (for ownership)
│   ├── request.py            # Maintenance requests
│   └── request_stage.py      # Kanban stages
├── views/
│   ├── equipment_views.xml
│   ├── team_views.xml
│   ├── request_views.xml
│   └── menu_views.xml
├── security/
│   ├── security_groups.xml   # User roles
│   └── ir.model.access.csv   # Access rights
├── data/
│   ├── stage_data.xml        # Default stages
│   └── sequence_data.xml     # Request numbering
└── demo/
    └── demo_data.xml         # Demo/sample data
```

## License

LGPL-3
