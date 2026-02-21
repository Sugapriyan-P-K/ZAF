# Mock databases to simulate the actual IT infrastructure environment

COMPANY_CATALOG = """
[SOFTWARE]
- Productivity: Google Workspace (Standard for all users)
- Project Management: Jira Enterprise (Standard), Monday.com (Marketing only)
- Whiteboarding: Lucidchart (Standard for Engineering/Product)
- Diagramming: Visio (Legacy - Do not issue new licenses)
- Cloud Storage: OneDrive (Enterprise standard, HIPAA/SOC2 compliant), Box (External contractors only)
- IDE: IntelliJ IDEA Ultimate (Backend Devs), VS Code (Frontend/General), Cursor (AI Engineers only)
- Design: Figma (Standard), Adobe Creative Cloud (Designers only)

[HARDWARE]
- Tier 1 (Standard): MacBook Air M3 16GB RAM / Lenovo ThinkPad T14 16GB RAM
- Tier 2 (Power User): MacBook Pro M3 Pro 36GB RAM / Dell Precision Workstation 32GB RAM
- Tier 3 (Extreme): MacBook Pro M3 Max 64GB RAM / Custom PC RTX 4090 (Requires VP Approval and massive justification)
- Peripherals: Standard Dell 27" Monitors, Keychron keyboards, Logitech MX Master mice.
"""

MOCK_USERS = {
    "alice": {
        "role": "Frontend Developer",
        "current_hardware": ["MacBook Air M2 8GB RAM"],
        "current_software": ["VS Code", "Google Workspace", "Figma"]
    },
    "bob": {
        "role": "Marketing Manager",
        "current_hardware": ["Dell XPS 13 16GB RAM"],
        "current_software": ["Google Workspace", "Monday.com"]
    },
    "charlie": {
        "role": "AI Researcher",
        "current_hardware": ["MacBook Pro M3 Pro 36GB"],
        "current_software": ["Cursor", "Google Workspace", "AWS Access"]
    }
}
