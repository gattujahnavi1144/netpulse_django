# NetPulse Django Backend and Admin

This is an independent Django implementation of the NetPulse network-monitoring scenario. It uses its own default SQLite database at `db.sqlite3`; it does not connect to another NetPulse application or database.

## Setup

Python 3.12 or newer is recommended. From the project root, create and activate a virtual environment, then install the pinned dependencies.

Windows PowerShell:

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, allow scripts for the current terminal session with `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again.

## Database and migrations

The `devices` app is installed in the project settings. Its `Device` model records a unique device ID, name, type (Router, Switch, or Server), IP address, status (Online by default, or Offline), location, and creation timestamp.

```bash
python manage.py check
python manage.py makemigrations
python manage.py migrate
python manage.py makemigrations --check --dry-run
python manage.py showmigrations devices
```

`makemigrations` creates migration files from model changes. `migrate` applies them to the local SQLite database. After changing a model, run both commands again.

## Django ORM

Start the Django shell with `python manage.py shell`, then try:

```python
from devices.models import Device

Device.objects.create(
    device_id="NP-001",
    device_name="Core Router",
    device_type=Device.DeviceType.ROUTER,
    ip_address="192.0.2.10",
    location="Main office",
)
Device.objects.all()
Device.objects.count()
Device.objects.filter(status=Device.Status.ONLINE)
Device.objects.filter(device_type=Device.DeviceType.ROUTER)
Device.objects.filter(location="Chennai")
Device.objects.filter(device_name__icontains="router")
```

`all()` builds a query for every device and `count()` returns a database count. `filter()` adds SQL conditions such as equality for status, type, and location; `__icontains` maps to a case-insensitive substring match. QuerySets are lazy until evaluated, and Django parameterizes query values.

## Seed data

Run the idempotent seed command from the project root:

```bash
python manage.py seed_devices
```

It adds 15 predefined devices using `get_or_create`: 5 routers, 5 switches, and 5 servers across Chennai, Bengaluru, Hyderabad, Coimbatore, and Mumbai. On an empty device table the expected dashboard totals are 15 devices, 11 online, 4 offline, and 5 locations. The command reports created, existing, and current total counts. Existing rows with matching device IDs are left unchanged, unrelated learner records are preserved, and totals reflect all records already in the database.

## Admin

Create an administrator interactively so Django can prompt privately for credentials:

```bash
python manage.py createsuperuser
```

Do not put the superuser's credentials in source code or commit them. Start the development server with `python manage.py runserver` and open `http://127.0.0.1:8000/admin/`. The device list supports searching by ID, name, and IP address, filtering by type and status, and ordering by device ID. Django Admin provides the default create, edit, and delete workflows.

## Tests

Run the model and admin registration tests with:

```bash
python manage.py test devices
```

## Server-rendered frontend

The frontend is rendered by Django templates and plain CSS. Routes are `/` for the live overview dashboard, `/devices/` for the searchable inventory, and `/admin/` for Django Admin. Inventory filters use GET parameters and only read device records.

The request follows Django's MTV flow: browser request -> URL pattern -> view -> model/ORM query -> SQLite -> template -> browser response. The URLconf selects a view, the view reads data through the model, and the template renders the response without a frontend framework or REST API.

## Screenshot checklist

- [ ] Overview dashboard showing the live total, online, offline, and location counts.
- [ ] Device inventory showing all seven columns and the seeded device rows.
- [ ] Inventory search by device name, ID, IP address, and location.
- [ ] Inventory filtered by type and status, including a no-results state and Clear action.
- [ ] Add Device opening the Django Admin creation form.
- [ ] Django Admin list showing search and type/status filters.
- [ ] Desktop and narrow/mobile layouts with no clipped page content.