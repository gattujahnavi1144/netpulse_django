from django.core.management.base import BaseCommand
from django.db import transaction

from devices.models import Device


SEED_DEVICES = (
	{
		'device_id': 'NP-RTR-CHN-01',
		'device_name': 'Chennai Core Edge Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.40.1.1',
		'status': Device.Status.ONLINE,
		'location': 'Chennai',
	},
	{
		'device_id': 'NP-RTR-BLR-01',
		'device_name': 'Bengaluru WAN Gateway Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.40.2.1',
		'status': Device.Status.ONLINE,
		'location': 'Bengaluru',
	},
	{
		'device_id': 'NP-RTR-HYD-01',
		'device_name': 'Hyderabad Distribution Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.40.3.1',
		'status': Device.Status.ONLINE,
		'location': 'Hyderabad',
	},
	{
		'device_id': 'NP-RTR-CBE-01',
		'device_name': 'Coimbatore Branch Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.40.4.1',
		'status': Device.Status.ONLINE,
		'location': 'Coimbatore',
	},
	{
		'device_id': 'NP-RTR-MUM-01',
		'device_name': 'Mumbai Backbone Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.40.5.1',
		'status': Device.Status.ONLINE,
		'location': 'Mumbai',
	},
	{
		'device_id': 'NP-SW-CHN-01',
		'device_name': 'Chennai Access Layer Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.40.11.2',
		'status': Device.Status.ONLINE,
		'location': 'Chennai',
	},
	{
		'device_id': 'NP-SW-BLR-01',
		'device_name': 'Bengaluru Data Center Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.40.12.2',
		'status': Device.Status.ONLINE,
		'location': 'Bengaluru',
	},
	{
		'device_id': 'NP-SW-HYD-01',
		'device_name': 'Hyderabad Campus Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.40.13.2',
		'status': Device.Status.ONLINE,
		'location': 'Hyderabad',
	},
	{
		'device_id': 'NP-SW-CBE-01',
		'device_name': 'Coimbatore Office Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.40.14.2',
		'status': Device.Status.ONLINE,
		'location': 'Coimbatore',
	},
	{
		'device_id': 'NP-SW-MUM-01',
		'device_name': 'Mumbai Transit Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.40.15.2',
		'status': Device.Status.OFFLINE,
		'location': 'Mumbai',
	},
	{
		'device_id': 'NP-SRV-CHN-01',
		'device_name': 'Chennai Monitoring Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.40.21.10',
		'status': Device.Status.ONLINE,
		'location': 'Chennai',
	},
	{
		'device_id': 'NP-SRV-BLR-01',
		'device_name': 'Bengaluru Application Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.40.22.10',
		'status': Device.Status.OFFLINE,
		'location': 'Bengaluru',
	},
	{
		'device_id': 'NP-SRV-HYD-01',
		'device_name': 'Hyderabad Database Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.40.23.10',
		'status': Device.Status.ONLINE,
		'location': 'Hyderabad',
	},
	{
		'device_id': 'NP-SRV-CBE-01',
		'device_name': 'Coimbatore File Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.40.24.10',
		'status': Device.Status.OFFLINE,
		'location': 'Coimbatore',
	},
	{
		'device_id': 'NP-SRV-MUM-01',
		'device_name': 'Mumbai Backup Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.40.25.10',
		'status': Device.Status.OFFLINE,
		'location': 'Mumbai',
	},
)


class Command(BaseCommand):
	help = 'Add predefined NetPulse devices without changing existing records.'

	def handle(self, *args, **options):
		created_count = 0
		existing_count = 0

		with transaction.atomic():
			for device in SEED_DEVICES:
				defaults = {
					field: value
					for field, value in device.items()
					if field != 'device_id'
				}
				_, created = Device.objects.get_or_create(
					device_id=device['device_id'],
					defaults=defaults,
				)
				if created:
					created_count += 1
				else:
					existing_count += 1

		self.stdout.write(f'Created: {created_count}')
		self.stdout.write(f'Existing (left unchanged): {existing_count}')
		self.stdout.write(f'Current total devices: {Device.objects.count()}')