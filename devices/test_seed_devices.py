from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from devices.management.commands.seed_devices import SEED_DEVICES
from devices.models import Device


class SeedDevicesCommandTests(TestCase):
	def run_seed(self):
		output = StringIO()
		call_command('seed_devices', stdout=output)
		return output.getvalue()

	def create_existing_device(self, device_id, **overrides):
		fields = {
			'device_name': 'Learner-managed device',
			'device_type': Device.DeviceType.SERVER,
			'ip_address': '172.16.0.25',
			'status': Device.Status.OFFLINE,
			'location': 'Learner lab',
		}
		fields.update(overrides)
		return Device.objects.create(device_id=device_id, **fields)

	def test_seed_creates_exact_counts_and_dashboard_summary(self):
		output = self.run_seed()

		self.assertEqual(Device.objects.count(), 15)
		self.assertEqual(
			Device.objects.filter(device_type=Device.DeviceType.ROUTER).count(), 5
		)
		self.assertEqual(
			Device.objects.filter(device_type=Device.DeviceType.SWITCH).count(), 5
		)
		self.assertEqual(
			Device.objects.filter(device_type=Device.DeviceType.SERVER).count(), 5
		)
		self.assertEqual(
			Device.objects.filter(status=Device.Status.ONLINE).count(), 11
		)
		self.assertEqual(
			Device.objects.filter(status=Device.Status.OFFLINE).count(), 4
		)
		self.assertEqual(
			Device.objects.values('location').distinct().count(), 5
		)
		self.assertIn('Created: 15', output)
		self.assertIn('Existing (left unchanged): 0', output)
		self.assertIn('Current total devices: 15', output)

		response = self.client.get(reverse('dashboard'))
		self.assertEqual(
			response.context['summary'],
			{'total': 15, 'online': 11, 'offline': 4, 'locations': 5},
		)

	def test_seed_is_idempotent(self):
		self.run_seed()
		second_output = self.run_seed()

		self.assertEqual(Device.objects.count(), 15)
		self.assertIn('Created: 0', second_output)
		self.assertIn('Existing (left unchanged): 15', second_output)
		self.assertIn('Current total devices: 15', second_output)

	def test_existing_seed_id_is_not_overwritten(self):
		seeded_id = SEED_DEVICES[0]['device_id']
		existing = self.create_existing_device(
			seeded_id,
			device_name='Learner override that must stay',
		)

		output = self.run_seed()
		existing.refresh_from_db()

		self.assertEqual(existing.device_name, 'Learner override that must stay')
		self.assertEqual(existing.device_type, Device.DeviceType.SERVER)
		self.assertEqual(existing.ip_address, '172.16.0.25')
		self.assertEqual(existing.status, Device.Status.OFFLINE)
		self.assertEqual(existing.location, 'Learner lab')
		self.assertEqual(Device.objects.count(), 15)
		self.assertIn('Created: 14', output)
		self.assertIn('Existing (left unchanged): 1', output)

	def test_unrelated_existing_learner_record_is_preserved(self):
		existing = self.create_existing_device('LEARNER-KEEP-01')

		self.run_seed()
		existing.refresh_from_db()

		self.assertEqual(existing.device_name, 'Learner-managed device')
		self.assertEqual(existing.location, 'Learner lab')
		self.assertTrue(Device.objects.filter(device_id='LEARNER-KEEP-01').exists())
		self.assertEqual(Device.objects.count(), 16)

	def test_inventory_search_filters_and_add_device_link(self):
		self.run_seed()

		search_response = self.client.get(
			reverse('device_list'),
			{'q': 'Chennai'},
		)
		self.assertEqual(search_response.context['devices'].count(), 3)

		filter_response = self.client.get(
			reverse('device_list'),
			{
				'device_type': Device.DeviceType.SERVER,
				'status': Device.Status.OFFLINE,
			},
		)
		self.assertEqual(filter_response.context['devices'].count(), 3)
		self.assertTrue(
			all(
				device.device_type == Device.DeviceType.SERVER
				and device.status == Device.Status.OFFLINE
				for device in filter_response.context['devices']
			)
		)

		inventory_response = self.client.get(reverse('device_list'))
		self.assertContains(
			inventory_response,
			f'href="{reverse("admin:devices_device_add")}"',
		)

	def test_admin_search_and_type_status_filters(self):
		self.run_seed()
		user = get_user_model().objects.create_user(
			username='seed-test-admin',
			is_staff=True,
			is_superuser=True,
		)
		self.client.force_login(user)
		changelist_url = reverse('admin:devices_device_changelist')

		search_response = self.client.get(
			changelist_url,
			{'q': 'NP-RTR-CHN-01'},
		)
		self.assertEqual(search_response.context['cl'].result_count, 1)
		self.assertContains(search_response, 'Chennai Core Edge Router')

		type_response = self.client.get(
			changelist_url,
			{'device_type__exact': Device.DeviceType.SWITCH},
		)
		self.assertEqual(type_response.context['cl'].result_count, 5)

		status_response = self.client.get(
			changelist_url,
			{'status__exact': Device.Status.OFFLINE},
		)
		self.assertEqual(status_response.context['cl'].result_count, 4)