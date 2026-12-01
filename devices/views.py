from django.db.models import Count, Q
from django.shortcuts import render

from .models import Device


def dashboard(request):
	summary = Device.objects.aggregate(
		total=Count('pk'),
		online=Count('pk', filter=Q(status=Device.Status.ONLINE)),
		offline=Count('pk', filter=Q(status=Device.Status.OFFLINE)),
		locations=Count('location', distinct=True),
	)
	return render(
		request,
		'devices/dashboard.html',
		{
			'summary': summary,
			'recent_devices': Device.objects.order_by('-created_at')[:5],
		},
	)


def device_list(request):
	search_query = request.GET.get('q', '').strip()
	selected_type = request.GET.get('device_type', '')
	selected_status = request.GET.get('status', '')

	valid_types = {value for value, label in Device.DeviceType.choices}
	valid_statuses = {value for value, label in Device.Status.choices}
	if selected_type not in valid_types:
		selected_type = ''
	if selected_status not in valid_statuses:
		selected_status = ''

	devices = Device.objects.all()
	if search_query:
		devices = devices.filter(
			Q(device_name__icontains=search_query)
			| Q(device_id__icontains=search_query)
			| Q(ip_address__icontains=search_query)
			| Q(location__icontains=search_query)
		)
	if selected_type:
		devices = devices.filter(device_type=selected_type)
	if selected_status:
		devices = devices.filter(status=selected_status)

	return render(
		request,
		'devices/device_list.html',
		{
			'devices': devices.order_by('device_id'),
			'search_query': search_query,
			'selected_type': selected_type,
			'selected_status': selected_status,
			'device_types': Device.DeviceType.choices,
			'statuses': Device.Status.choices,
		},
	)
