from urllib.parse import urlencode

from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from django.utils.translation import get_language, gettext as _

from .detail_engine import build_card_detail_en, build_card_detail_th
from .models import Card
from spreads.models import Spread


def card_library_view(request):
	query = (request.GET.get('q') or '').strip()
	raw_filters = request.GET.getlist('filter')
	normalized_filters = []
	for entry in raw_filters:
		for token in (entry or '').split(','):
			token = token.strip().lower()
			if token:
				normalized_filters.append(token)

	filter_map = {
		'major': {'arcana_type': Card.ARCANA_MAJOR},
		'cups': {'arcana_type': Card.ARCANA_MINOR, 'suit': Card.SUIT_CUPS},
		'pentacles': {'arcana_type': Card.ARCANA_MINOR, 'suit': Card.SUIT_PENTACLES},
		'swords': {'arcana_type': Card.ARCANA_MINOR, 'suit': Card.SUIT_SWORDS},
		'wands': {'arcana_type': Card.ARCANA_MINOR, 'suit': Card.SUIT_WANDS},
	}
	active_filters = sorted({key for key in normalized_filters if key in filter_map})

	cards = Card.objects.all()
	if active_filters:
		filter_q = Q()
		for key in active_filters:
			filter_q |= Q(**filter_map[key])
		cards = cards.filter(filter_q)

	if query:
		cards = cards.filter(
			Q(name__icontains=query)
			| Q(thai_pronunciation__icontains=query)
		)

	count_map = {
		'all': Card.objects.count(),
		'major': Card.objects.filter(arcana_type=Card.ARCANA_MAJOR).count(),
		'cups': Card.objects.filter(arcana_type=Card.ARCANA_MINOR, suit=Card.SUIT_CUPS).count(),
		'pentacles': Card.objects.filter(arcana_type=Card.ARCANA_MINOR, suit=Card.SUIT_PENTACLES).count(),
		'swords': Card.objects.filter(arcana_type=Card.ARCANA_MINOR, suit=Card.SUIT_SWORDS).count(),
		'wands': Card.objects.filter(arcana_type=Card.ARCANA_MINOR, suit=Card.SUIT_WANDS).count(),
	}

	filter_definitions = [
		('all', _('All Cards')),
		('major', _('Major Arcana')),
		('cups', _('Cups')),
		('pentacles', _('Pentacles')),
		('swords', _('Swords')),
		('wands', _('Wands')),
	]

	def _build_querystring(next_active):
		params = {}
		if query:
			params['q'] = query
		for value in next_active:
			params.setdefault('filter', []).append(value)
		return urlencode(params, doseq=True)

	filter_options = []
	for key, label in filter_definitions:
		if key == 'all':
			next_active = []
			is_active = not active_filters
		else:
			toggled = set(active_filters)
			if key in toggled:
				toggled.remove(key)
			else:
				toggled.add(key)
			next_active = sorted(toggled)
			is_active = key in active_filters

		querystring = _build_querystring(next_active)
		filter_options.append(
			{
				'key': key,
				'label': label,
				'count': count_map.get(key, 0),
				'is_active': is_active,
				'url': f'?{querystring}' if querystring else '',
			}
		)

	lang = get_language() or 'en'

	entries = []
	for card in cards:
		if lang.startswith('th'):
			detail = build_card_detail_th(card)
		else:
			detail = build_card_detail_en(card)

		entries.append({'card': card, 'detail': detail})

	return render(
		request,
		'card_library.html',
		{
			'entries': entries,
			'query': query,
			'active_filters': active_filters,
			'has_active_filter': bool(active_filters),
			'filter_options': filter_options,
			'active_filter_label': ', '.join(dict(filter_definitions)[item] for item in active_filters),
		},
	)


def daily_card_view(request):
	cards = Card.objects.all()
	lang = get_language() or 'en'
	return render(request, 'cards/daily_card.html', {'cards': cards, 'lang': lang})


def self_reading_view(request):
	cards = Card.objects.all()
	spreads = Spread.objects.filter(number_of_cards__in=[3, 5, 10]).prefetch_related('positions')
	lang = get_language() or 'en'
	return render(
		request,
		'cards/self_reading.html',
		{
			'cards': cards,
			'spreads': spreads,
			'lang': lang,
		},
	)


def card_detail_view(request, card_id):
	card = get_object_or_404(Card, pk=card_id)
	lang = get_language() or 'en'
	ordered_cards = list(Card.objects.order_by('arcana_type', 'suit', 'number', 'id').only('id', 'name'))
	prev_card = None
	next_card = None

	for idx, item in enumerate(ordered_cards):
		if item.id == card.id:
			if idx > 0:
				prev_card = ordered_cards[idx - 1]
			if idx < len(ordered_cards) - 1:
				next_card = ordered_cards[idx + 1]
			break

	if lang.startswith('th'):
		detail = build_card_detail_th(card)
	else:
		detail = build_card_detail_en(card)

	return render(
		request,
		'cards/card_detail.html',
		{
			'card': card,
			'detail': detail,
			'prev_card': prev_card,
			'next_card': next_card,
		},
	)
