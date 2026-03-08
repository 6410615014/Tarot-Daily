from datetime import timedelta

from django.db.models import Count
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone
from django.utils.translation import gettext as _
from accounts.permissions import require_training_mode

from .models import JournalEntry
from readings.models import ReadingCard
from readings.models import Reading


@login_required
@require_training_mode
def journal_list_view(request):
	entries = JournalEntry.objects.select_related('reading', 'reading__spread').filter(user=request.user)
	paginator = Paginator(entries, 8)
	page_obj = paginator.get_page(request.GET.get('page'))
	return render(request, 'journal.html', {'entries': page_obj.object_list, 'page_obj': page_obj})


@login_required
@require_training_mode
def journal_analytics_view(request):
	entries = JournalEntry.objects.select_related('reading').filter(user=request.user)
	readings = entries.values('reading_id')
	now = timezone.localtime()
	today = now.date()
	start_14 = today - timedelta(days=13)
	start_30 = today - timedelta(days=29)

	category_label_map = dict(Reading.QUESTION_CATEGORY_CHOICES)
	subcategory_label_map = dict(Reading.QUESTION_SUBCATEGORY_CHOICES)

	category_counts = (
		entries.values('reading__question_category')
		.annotate(total=Count('id'))
		.order_by('-total')
	)
	category_counts = [
		{
			'key': item['reading__question_category'],
			'label': str(category_label_map.get(item['reading__question_category'], item['reading__question_category'])),
			'total': item['total'],
		}
		for item in category_counts
	]
	subcategory_counts = (
		entries.values('reading__question_subcategory')
		.annotate(total=Count('id'))
		.order_by('-total')[:5]
	)
	subcategory_counts = [
		{
			'key': item['reading__question_subcategory'],
			'label': str(subcategory_label_map.get(item['reading__question_subcategory'], item['reading__question_subcategory'])),
			'total': item['total'],
		}
		for item in subcategory_counts
	]
	orientation_counts = (
		ReadingCard.objects.filter(reading_id__in=readings)
		.values('orientation')
		.annotate(total=Count('id'))
	)
	suit_counts = (
		ReadingCard.objects.filter(reading_id__in=readings, card__suit__isnull=False)
		.exclude(card__suit='')
		.values('card__suit')
		.annotate(total=Count('id'))
		.order_by('-total')
	)

	upright_total = next((item['total'] for item in orientation_counts if item['orientation'] == 'upright'), 0)
	reversed_total = next((item['total'] for item in orientation_counts if item['orientation'] == 'reversed'), 0)
	total_cards = upright_total + reversed_total
	upright_ratio = round((upright_total / total_cards) * 100) if total_cards else 0

	recent_entries = entries.filter(created_at__date__gte=start_30)
	entries_last_7_days = entries.filter(created_at__date__gte=today - timedelta(days=6)).count()
	entries_last_30_days = recent_entries.count()

	activity_map = {item['created_at__date']: item['total'] for item in recent_entries.values('created_at__date').annotate(total=Count('id'))}
	last_14_days = []
	peak_day = 0
	for index in range(14):
		day = start_14 + timedelta(days=index)
		count = activity_map.get(day, 0)
		peak_day = max(peak_day, count)
		last_14_days.append({'label': day.strftime('%d %b'), 'count': count})

	for row in last_14_days:
		if peak_day <= 0:
			row['height'] = 8
		else:
			row['height'] = max(8, round((row['count'] / peak_day) * 100))

	distinct_days = sorted(set(entries.values_list('created_at__date', flat=True)))
	current_streak = 0
	if distinct_days:
		cursor = today
		day_set = set(distinct_days)
		while cursor in day_set:
			current_streak += 1
			cursor -= timedelta(days=1)

	top_suit = suit_counts[0]['card__suit'].title() if suit_counts else '-'
	top_category = category_counts[0]['label'] if category_counts else '-'

	if current_streak >= 7:
		insight = _('Great momentum. You have built a weekly consistency streak.')
	elif current_streak >= 3:
		insight = _('Nice consistency. Keep the streak going with short daily reflections.')
	elif entries_last_7_days > 0:
		insight = _('You are active this week. A fixed reading time can help stabilize your rhythm.')
	else:
		insight = _('No entries this week yet. Try a quick one-card reading to restart your flow.')

	return render(
		request,
		'journal_analytics.html',
		{
			'total_entries': entries.count(),
			'total_cards': total_cards,
			'upright_ratio': upright_ratio,
			'category_counts': category_counts,
			'subcategory_counts': subcategory_counts,
			'suit_counts': suit_counts,
			'entries_last_7_days': entries_last_7_days,
			'entries_last_30_days': entries_last_30_days,
			'current_streak': current_streak,
			'last_14_days': last_14_days,
			'peak_day': peak_day,
			'top_suit': top_suit,
			'top_category': top_category,
			'insight': insight,
		},
	)
