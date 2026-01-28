# Team Project

This repository has been created to store your Team Project.

You may edit it as you like, but please do not remove the default topics or the project members list. These need to stay as currently defined in order for your lecturer to be able to find and mark your work.

## Getting Started
### 1. Create and activate a virtual environment
#### Windows
```powershell
python -m venv .venv
.venv\Scripts\activate
```
#### macOS / Linux
```bash
python -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Django development server
```bash
python manage.py runserver
```

## System Architecture

A high-level overview of how different users will interact with the Django apps in the system. 
The `Orders` app in this diagram stores and manages all order data, providing endpoints to other apps.

```mermaid
graph TD 
    Customer -->|view/filter menu and place order| MenuApp
    MenuApp -->|"call Orders.createOrder()"| OrdersApp
    Waiter -->|update menu| MenuApp

    Waiter -->|"view times and <br/>set order status(placed, cancelled, <br/>in-progress, ready, delivered)"| OrdersApp

    Kitchen -->|"view times and <br/>set order status(in-progress, ready)"| OrdersApp

    Customer -->|create alert| AlertsApp
    Waiter -->|create and view alerts| AlertsApp

    OrdersApp -->|"call Alerts.createAlert()"| AlertsApp
```

## Contributing
### Overview
- Reference an issue and create a branch for every task.
- Write tests before you code. 
- Link commits to your issue.
- Open a merge request for your branch when finished, linking to your GitLab Issue.
- Gain approval from at least one other reviewer before you merge.

### Issue and MR Templates
Please use the standard templates for Issues and MRs. Issues must reference a user story if applicable.
MRs must reference or close an issue (Refs #<issue_num> or Closes #<issue_num>). Referencing a closed but relevant issue is ok.
Feel free to suggest changes for the templates these are stored in `.gitlab/`.

### Issue Boards and Tags
Change the issue of a status when you pick it up (`To do` / `in-progress` / `Done`).
Use labels `Blocked` and `Ready for review` for your issue when relevant. 
The `User Story` label exists to separate user stories from tasks on the issue board. 