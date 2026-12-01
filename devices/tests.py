from django.contrib import admin
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from .admin import DeviceAdmin
from .models import Device


class DeviceModelTests(TestCase):
	def make_device(self, **overrides):
		fields = {
			'device_id': 'NP-001',
			'device_name': 'Core Router',
			'device_type': Device.DeviceType.ROUTER,
			'ip_address': '192.0.2.10',
			'location': 'Main office',
		}
		fields.update(overrides)
		return Device.objects.create(**fields)

	def test_status_defaults_to_online_and_created_at_is_set(self):
		device = self.make_device()

		self.assertEqual(device.status, Device.Status.ONLINE)
		self.assertIsNotNone(device.created_at)

	def test_device_id_must_be_unique(self):
		self.make_device()

		with self.assertRaises(IntegrityError):
			with transaction.atomic():
				self.make_device(device_name='Duplicate ID')

	def test_string_representation_includes_id_and_name(self):
		device = self.make_device()

		self.assertEqual(str(device), 'NP-001 - Core Router')


class DeviceAdminTests(TestCase):
	def test_device_is_registered_with_expected_admin_options(self):
		self.assertIn(Device, admin.site._registry)
		device_admin = admin.site._registry[Device]

		self.assertIsInstance(device_admin, DeviceAdmin)
		self.assertEqual(
			device_admin.list_display,
			(
				'device_id',
				'device_name',
				'device_type',
				'ip_address',
				'status',
				'location',
			),
		)
		self.assertEqual(
			device_admin.search_fields,
			('device_id', 'device_name', 'ip_address'),
		)
		self.assertEqual(device_admin.list_filter, ('device_type', 'status'))
		self.assertEqual(device_admin.ordering, ('device_id',))


class DevicePageTests(TestCase):
	def create_device(self, device_id, **overrides):
		fields = {
			'device_name': 'Core Router',
			'device_type': Device.DeviceType.ROUTER,
			'ip_address': '192.0.2.10',
			'status': Device.Status.ONLINE,
			'location': 'Main office',
		}
		fields.update(overrides)
		return Device.objects.create(device_id=device_id, **fields)

	def test_dashboard_shows_live_device_counts(self):
		self.create_device('NP-001', location='Main office')
		self.create_device(
			'NP-002',
			status=Device.Status.OFFLINE,
			location='Main office',
		)
		self.create_device('NP-003', location='Branch office')

		response = self.client.get(reverse('dashboard'))

		self.assertEqual(response.status_code, 200)
		self.assertEqual(
			response.context['summary'],
			{'total': 3, 'online': 2, 'offline': 1, 'locations': 2},
		)

	def test_inventory_displays_device_fields(self):
		self.create_device('NP-101')

		response = self.client.get(reverse('device_list'))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'NP-101')
		self.assertContains(response, 'Core Router')
		self.assertContains(response, '192.0.2.10')
		self.assertContains(response, 'Main office')

	def test_search_matches_name_id_ip_and_location(self):
		self.create_device(
			'NP-202',
			device_name='Branch Switch',
			device_type=Device.DeviceType.SWITCH,
			ip_address='198.51.100.22',
			location='North campus',
		)
		self.create_device('NP-303', device_name='Unrelated Server')

		for query in ('Branch', 'NP-202', '198.51.100.22', 'North campus'):
			with self.subTest(query=query):
				response = self.client.get(reverse('device_list'), {'q': query})
				self.assertEqual(
					list(response.context['devices'].values_list('device_id', flat=True)),
					['NP-202'],
				)

	def test_type_and_status_filters_can_be_combined(self):
		self.create_device('NP-401')
		target = self.create_device(
			'NP-402',
			device_name='Branch Switch',
			device_type=Device.DeviceType.SWITCH,
			status=Device.Status.OFFLINE,
		)
		self.create_device(
			'NP-403',
			device_type=Device.DeviceType.SWITCH,
			status=Device.Status.ONLINE,
		)

		response = self.client.get(
			reverse('device_list'),
			{'device_type': Device.DeviceType.SWITCH, 'status': Device.Status.OFFLINE},
		)

		self.assertEqual(list(response.context['devices']), [target])
		self.assertContains(response, 'value="Switch" selected')
		self.assertContains(response, 'value="Offline" selected')

	def test_empty_inventory_has_an_empty_state(self):
		response = self.client.get(reverse('device_list'))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'No devices match')
		self.assertContains(response, 'Clear filters')
