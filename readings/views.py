import logging
import random
from collections import Counter

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import get_language, gettext as _

from cards.models import Card
from accounts.models import UserProfile
from accounts.permissions import require_training_mode
from journal.models import JournalEntry
from spreads.models import Spread
from tarot_training.rate_limit import is_limited

from .forms import ReadingQuestionForm, TrainingModeForm
from .models import Reading, ReadingCard


logger = logging.getLogger(__name__)
QUIZ_SESSION_KEY = 'tarot_quiz_state'
QUIZ_MODE_NORMAL = 'normal'
QUIZ_MODE_MISTAKES = 'mistakes'


def _extract_primary_keyword(raw_keywords):
	parts = [kw.strip() for kw in (raw_keywords or '').split(',') if kw.strip()]
	return parts[0] if parts else None


def _build_quiz_options(card, all_cards, is_th):
	correct = _extract_primary_keyword(card.keywords_th if is_th and card.keywords_th else card.keywords)
	if not correct:
		correct = card.name

	distractors = []
	for pool_card in all_cards:
		if pool_card.id == card.id:
			continue
		kw = _extract_primary_keyword(pool_card.keywords_th if is_th and pool_card.keywords_th else pool_card.keywords)
		if kw and kw.lower() != correct.lower() and kw not in distractors:
			distractors.append(kw)

	random.shuffle(distractors)
	options = [correct] + distractors[:3]
	while len(options) < 4:
		fallback = f'{card.name} {len(options) + 1}'
		if fallback not in options:
			options.append(fallback)
	random.shuffle(options)
	return options, correct


def _quiz_state_from_session(request):
	state = request.session.get(QUIZ_SESSION_KEY)
	if not state or not isinstance(state, dict):
		state = {
			'asked_ids': [],
			'score': 0,
			'total': 0,
			'current_card_id': None,
			'options': [],
			'review_queue': [],
			'review_generated': 0,
			'mistake_stats': {},
			'mode': QUIZ_MODE_NORMAL,
		}
	return state


def _seed_mistake_practice_queue(state):
	mistake_stats = state.get('mistake_stats', {}) or {}
	queue = []
	for card_id, stat in mistake_stats.items():
		wrong = int((stat or {}).get('wrong', 0))
		right = int((stat or {}).get('right', 0))
		if wrong <= 0:
			continue
		repeats = max(1, (wrong * 2) - right)
		queue.extend([int(card_id)] * repeats)
	random.shuffle(queue)
	return queue


def _build_mistake_rows(state, all_cards):
	card_by_id = {card.id: card for card in all_cards}
	rows = []
	for card_id, stat in (state.get('mistake_stats', {}) or {}).items():
		try:
			numeric_id = int(card_id)
		except (TypeError, ValueError):
			continue
		card = card_by_id.get(numeric_id)
		if not card:
			continue
		wrong = int((stat or {}).get('wrong', 0))
		right = int((stat or {}).get('right', 0))
		if wrong <= 0:
			continue
		attempts = wrong + right
		accuracy = round((right / attempts) * 100) if attempts else 0
		rows.append(
			{
				'card': card,
				'wrong': wrong,
				'right': right,
				'attempts': attempts,
				'accuracy': accuracy,
			}
		)
	rows.sort(key=lambda item: (-item['wrong'], item['accuracy'], item['card'].name))
	return rows


def home(request):
	show_onboarding = False
	if request.user.is_authenticated:
		profile, _ = UserProfile.objects.get_or_create(user=request.user)
		if request.GET.get('onboarding') == 'dismiss':
			request.session['onboarding_seen'] = True
			return redirect('home')
		if profile.usage_mode == UserProfile.MODE_TRAINING and not request.session.get('onboarding_seen'):
			show_onboarding = not Reading.objects.filter(user=request.user).exists()

	return render(request, 'home.html', {'show_onboarding': show_onboarding})


@login_required
@require_training_mode
def quiz_mode_view(request):
	if request.GET.get('reset') == '1':
		request.session.pop(QUIZ_SESSION_KEY, None)
		messages.success(request, _('Quiz restarted. Good luck!'))
		return redirect('quiz_mode')

	lang = get_language() or 'en'
	is_th = lang.startswith('th')
	all_cards = list(Card.objects.all())
	if len(all_cards) < 4:
		messages.error(request, _('Quiz mode needs at least 4 cards in the library.'))
		return redirect('card_library')

	state = _quiz_state_from_session(request)

	if request.GET.get('practice') == 'mistakes':
		review_queue = _seed_mistake_practice_queue(state)
		if not review_queue:
			messages.info(request, _('No mistakes to review yet.'))
		else:
			state['mode'] = QUIZ_MODE_MISTAKES
			state['asked_ids'] = []
			state['score'] = 0
			state['total'] = 0
			state['current_card_id'] = None
			state['options'] = []
			state['review_queue'] = review_queue
			state['review_generated'] = len(review_queue)
			request.session[QUIZ_SESSION_KEY] = state
			request.session.modified = True
			messages.success(request, _('Practice mode started: focusing on your weak cards.'))
		return redirect('quiz_mode')

	if request.GET.get('mode') == 'normal' and state.get('mode') != QUIZ_MODE_NORMAL:
		state['mode'] = QUIZ_MODE_NORMAL
		state['asked_ids'] = []
		state['score'] = 0
		state['total'] = 0
		state['current_card_id'] = None
		state['options'] = []
		state['review_queue'] = []
		state['review_generated'] = 0
		request.session[QUIZ_SESSION_KEY] = state
		request.session.modified = True
		messages.info(request, _('Back to full deck practice.'))
		return redirect('quiz_mode')

	if request.method == 'POST':
		current_card_id = state.get('current_card_id')
		selected = (request.POST.get('answer') or '').strip()
		options = state.get('options') or []
		if current_card_id and selected and selected in options:
			card = Card.objects.filter(pk=current_card_id).first()
			if card:
				card_key = str(card.id)
				mistake_stats = state.setdefault('mistake_stats', {})
				card_stat = mistake_stats.setdefault(card_key, {'wrong': 0, 'right': 0})
				correct = _extract_primary_keyword(card.keywords_th if is_th and card.keywords_th else card.keywords) or card.name
				state['total'] = int(state.get('total', 0)) + 1
				if selected == correct:
					state['score'] = int(state.get('score', 0)) + 1
					card_stat['right'] = int(card_stat.get('right', 0)) + 1
					messages.success(request, _('Correct!'))
				else:
					card_stat['wrong'] = int(card_stat.get('wrong', 0)) + 1
					if state.get('mode') == QUIZ_MODE_NORMAL:
						repeats = 2
						state.setdefault('review_queue', []).extend([card.id] * repeats)
						state['review_generated'] = int(state.get('review_generated', 0)) + repeats
					messages.info(request, _('Not this one. Correct answer: %(answer)s') % {'answer': correct})
		state['current_card_id'] = None
		state['options'] = []
		request.session[QUIZ_SESSION_KEY] = state
		request.session.modified = True
		return redirect('quiz_mode')

	mode = state.get('mode', QUIZ_MODE_NORMAL)
	review_queue = [card_id for card_id in (state.get('review_queue') or []) if isinstance(card_id, int)]
	state['review_queue'] = review_queue
	asked_ids = set(state.get('asked_ids', []))
	remaining_cards = [card for card in all_cards if card.id not in asked_ids]

	if mode == QUIZ_MODE_MISTAKES and not review_queue:
		accuracy = round((state.get('score', 0) / state.get('total', 1)) * 100) if state.get('total') else 0
		context = {
			'quiz_finished': True,
			'score': state.get('score', 0),
			'total': state.get('total', 0),
			'accuracy': accuracy,
			'mode': mode,
			'mistake_rows': _build_mistake_rows(state, all_cards),
		}
		return render(request, 'quiz_mode.html', context)

	if mode == QUIZ_MODE_NORMAL and not remaining_cards and not review_queue:
		accuracy = round((state.get('score', 0) / state.get('total', 1)) * 100) if state.get('total') else 0
		context = {
			'quiz_finished': True,
			'score': state.get('score', 0),
			'total': state.get('total', 0),
			'accuracy': accuracy,
			'mode': mode,
			'mistake_rows': _build_mistake_rows(state, all_cards),
		}
		return render(request, 'quiz_mode.html', context)

	question_card = None
	current_card_id = state.get('current_card_id')
	if current_card_id:
		question_card = Card.objects.filter(pk=current_card_id).first()
	options = state.get('options') or []
	if not question_card or not options:
		if review_queue:
			next_id = review_queue.pop(0)
			state['review_queue'] = review_queue
			question_card = Card.objects.filter(pk=next_id).first()
		if not question_card:
			if mode == QUIZ_MODE_MISTAKES:
				context = {
					'quiz_finished': True,
					'score': state.get('score', 0),
					'total': state.get('total', 0),
					'accuracy': round((state.get('score', 0) / state.get('total', 1)) * 100) if state.get('total') else 0,
					'mode': mode,
					'mistake_rows': _build_mistake_rows(state, all_cards),
				}
				return render(request, 'quiz_mode.html', context)
			question_card = random.choice(remaining_cards)
		options, _correct = _build_quiz_options(question_card, all_cards, is_th)
		state['current_card_id'] = question_card.id
		state['options'] = options
		if mode == QUIZ_MODE_NORMAL and question_card.id not in asked_ids:
			state.setdefault('asked_ids', []).append(question_card.id)
		request.session[QUIZ_SESSION_KEY] = state
		request.session.modified = True

	progress_done = int(state.get('total', 0))
	if mode == QUIZ_MODE_MISTAKES:
		progress_total = max(1, int(state.get('review_generated', 0)))
	else:
		progress_total = max(len(all_cards), len(all_cards) + int(state.get('review_generated', 0)))

	context = {
		'quiz_finished': False,
		'question_card': question_card,
		'options': options,
		'score': state.get('score', 0),
		'total': state.get('total', 0),
		'progress_done': progress_done,
		'progress_total': progress_total,
		'mode': mode,
		'mistake_rows': _build_mistake_rows(state, all_cards),
	}
	return render(request, 'quiz_mode.html', context)


@login_required
@require_training_mode
def select_spread_view(request):
	spreads = Spread.objects.prefetch_related('positions').all()
	return render(request, 'select_spread.html', {'spreads': spreads})


def _clean_keywords(raw_keywords):
	return [kw.strip() for kw in (raw_keywords or '').split(',') if kw.strip()]


def _pick_keywords(rc, is_th):
	if is_th and rc.card.keywords_th:
		return _clean_keywords(rc.card.keywords_th)
	return _clean_keywords(rc.card.keywords)


def _pick_meaning(rc, is_th):
	if rc.orientation == ReadingCard.ORIENTATION_REVERSED:
		if is_th and rc.card.meaning_reversed_th:
			return rc.card.meaning_reversed_th
		return rc.card.meaning_reversed

	if is_th and rc.card.meaning_upright_th:
		return rc.card.meaning_upright_th
	return rc.card.meaning_upright


def _first_sentence(text, limit=165):
	text = (text or '').strip()
	if not text:
		return ''
	sentence = text.split('. ')[0].strip()
	if len(sentence) <= limit:
		return sentence
	return sentence[:limit].rstrip() + '...'


def _resolve_question_lens(question_category, question_subcategory, is_th):
	if is_th:
		mapping = {
			Reading.CATEGORY_LOVE: 'เลนส์ความรัก: โฟกัสที่ความซื่อสัตย์ทางอารมณ์ การสื่อสาร และขอบเขตที่ดีต่อกัน',
			Reading.CATEGORY_WORK: 'เลนส์การงาน: โฟกัสที่ลำดับความสำคัญ การตัดสินใจ และจังหวะการลงมือที่เป็นรูปธรรม',
			Reading.CATEGORY_FINANCE: 'เลนส์การเงิน: โฟกัสที่วินัยกระแสเงินสด การจัดการความเสี่ยง และความมั่นคงระยะยาว',
		}
		sub_mapping = {
			Reading.SUBCATEGORY_LOVE_SINGLE: 'โฟกัสย่อย: อ่านพลังการเปิดใจ ความชัดของคนใหม่ และสัญญาณที่ควรสังเกต',
			Reading.SUBCATEGORY_LOVE_TALKING: 'โฟกัสย่อย: อ่านความคืบหน้าการสื่อสาร ความสม่ำเสมอ และความตั้งใจที่แท้จริง',
			Reading.SUBCATEGORY_LOVE_RELATIONSHIP: 'โฟกัสย่อย: อ่านสมดุลการให้-รับ บทสนทนายาก และทิศทางความสัมพันธ์ระยะต่อไป',
			Reading.SUBCATEGORY_WORK_CHANGE: 'โฟกัสย่อย: อ่านความพร้อมต่อการเปลี่ยนงาน ความเสี่ยง และจังหวะที่เหมาะต่อการขยับ',
			Reading.SUBCATEGORY_WORK_PROJECT: 'โฟกัสย่อย: อ่านความชัดของเป้าหมายโปรเจกต์ จุดติดขัด และวิธีปิดงานให้เห็นผล',
			Reading.SUBCATEGORY_WORK_TEAM: 'โฟกัสย่อย: อ่านบรรยากาศทีม อิทธิพลของผู้เกี่ยวข้อง และแนวทางสื่อสารที่ทำให้ร่วมมือได้ดีขึ้น',
			Reading.SUBCATEGORY_FINANCE_INCOME: 'โฟกัสย่อย: อ่านศักยภาพเพิ่มรายได้ ช่องทางใหม่ และแรงเสียดทานที่ต้องปลดล็อก',
			Reading.SUBCATEGORY_FINANCE_SAVING: 'โฟกัสย่อย: อ่านวินัยการเงิน จุดรั่วของค่าใช้จ่าย และกลยุทธ์สะสมเงินอย่างต่อเนื่อง',
			Reading.SUBCATEGORY_FINANCE_INVESTMENT: 'โฟกัสย่อย: อ่านระดับความเสี่ยงที่รับได้ อคติการตัดสินใจ และจังหวะเข้าหรือรอ',
			Reading.SUBCATEGORY_GENERAL_DECISION: 'โฟกัสย่อย: อ่านทางเลือกหลัก-ทางเลือกรอง และผลกระทบในระยะสั้น/ยาว',
			Reading.SUBCATEGORY_GENERAL_TIMING: 'โฟกัสย่อย: อ่านจังหวะลงมือ สิ่งที่ต้องเตรียม และสัญญาณว่าควรรอหรือเดินหน้า',
		}
		base = mapping.get(question_category, 'เลนส์ทั่วไป: โฟกัสที่แรงขับภายใน สิ่งที่ควบคุมได้ และการตัดสินใจที่ชัดเจน')
		sub = sub_mapping.get(question_subcategory, 'โฟกัสย่อย: เน้นสิ่งที่ทำได้จริงใน 7 วันข้างหน้า')
		return f'{base}\n{sub}'

	mapping = {
		Reading.CATEGORY_LOVE: 'Love lens: focus on emotional honesty, communication quality, and healthy boundaries.',
		Reading.CATEGORY_WORK: 'Work lens: focus on priorities, decision timing, and practical execution.',
		Reading.CATEGORY_FINANCE: 'Finance lens: focus on cashflow discipline, risk control, and long-term stability.',
	}
	sub_mapping = {
		Reading.SUBCATEGORY_LOVE_SINGLE: 'Sub-focus: openness, green/red flags in new connections, and pacing.',
		Reading.SUBCATEGORY_LOVE_TALKING: 'Sub-focus: communication consistency, emotional availability, and intent alignment.',
		Reading.SUBCATEGORY_LOVE_RELATIONSHIP: 'Sub-focus: give-and-take balance, hard conversations, and relationship direction.',
		Reading.SUBCATEGORY_WORK_CHANGE: 'Sub-focus: readiness for transition, trade-offs, and timing of your move.',
		Reading.SUBCATEGORY_WORK_PROJECT: 'Sub-focus: project clarity, bottlenecks, and execution quality.',
		Reading.SUBCATEGORY_WORK_TEAM: 'Sub-focus: team dynamics, stakeholder influence, and communication strategy.',
		Reading.SUBCATEGORY_FINANCE_INCOME: 'Sub-focus: income expansion paths, constraints, and leverage points.',
		Reading.SUBCATEGORY_FINANCE_SAVING: 'Sub-focus: spending leaks, saving discipline, and debt control.',
		Reading.SUBCATEGORY_FINANCE_INVESTMENT: 'Sub-focus: risk appetite, decision bias, and entry timing.',
		Reading.SUBCATEGORY_GENERAL_DECISION: 'Sub-focus: main options, trade-offs, and short/long-term outcomes.',
		Reading.SUBCATEGORY_GENERAL_TIMING: 'Sub-focus: timing signals, prerequisites, and when to move versus wait.',
	}
	base = mapping.get(question_category, 'General lens: focus on internal drivers, controllable factors, and clear decisions.')
	sub = sub_mapping.get(question_subcategory, 'Sub-focus: practical next steps you can execute this week.')
	return f'{base}\n{sub}'


def _build_action_plan(question_category, question_subcategory, is_th):
	if is_th:
		if question_category == Reading.CATEGORY_LOVE:
			if question_subcategory == Reading.SUBCATEGORY_LOVE_SINGLE:
				return (
					'แนวทางนำไปใช้\n'
					'1) ระบุคุณสมบัติที่ต้องการจริง 3 ข้อ และไม่ต่อรอง 1 ข้อ\n'
					'2) ใช้ไพ่กลับหัวเป็นตัวกรอง red flag ก่อนทุ่มใจ\n'
					'3) วางจังหวะคุย/นัดที่ชัด เพื่อดูความสม่ำเสมอมากกว่าคำพูด'
				)
			if question_subcategory == Reading.SUBCATEGORY_LOVE_TALKING:
				return (
					'แนวทางนำไปใช้\n'
					'1) ตั้งบทสนทนาที่ชัดเจน 1 ประเด็นเกี่ยวกับความคาดหวัง\n'
					'2) ประเมินจากการกระทำจริงใน 7 วัน ว่ามีความสม่ำเสมอหรือไม่\n'
					'3) หากสัญญาณไม่ตรงกัน ให้กำหนดขอบเขตเพื่อลดความสับสน'
				)
			return (
				'แนวทางนำไปใช้\n'
				'1) ระบุความต้องการเชิงความสัมพันธ์ 1 ข้อ และสื่อสารตรงไปตรงมาภายใน 48 ชั่วโมง\n'
				'2) สังเกตไพ่กลับหัวว่าเตือนเรื่องการคาดหวังหรือบาดแผลเดิมตรงไหน แล้วตั้งขอบเขตที่ชัด\n'
				'3) ประเมินอีกครั้งหลังบทสนทนาจริงว่า ความสัมพันธ์ก้าวหน้าในทิศทางที่ปลอดภัยขึ้นหรือไม่'
			)
		if question_category == Reading.CATEGORY_WORK:
			if question_subcategory == Reading.SUBCATEGORY_WORK_CHANGE:
				return (
					'แนวทางนำไปใช้\n'
					'1) ทำตารางเปรียบเทียบงานเดิมกับงานเป้าหมาย 3 ด้านหลัก\n'
					'2) ไพ่กลับหัวให้มองเป็นความเสี่ยงก่อนย้าย เช่น รายได้/วัฒนธรรมทีม\n'
					'3) กำหนดเส้นตายตัดสินใจพร้อมเงื่อนไขที่ชัดเจน'
				)
			if question_subcategory == Reading.SUBCATEGORY_WORK_TEAM:
				return (
					'แนวทางนำไปใช้\n'
					'1) เลือกความขัดแย้ง 1 เรื่อง แล้วเตรียมประโยคสื่อสารแบบไม่กล่าวโทษ\n'
					'2) แยกสิ่งที่ควบคุมได้กับสิ่งที่ควบคุมไม่ได้ตามไพ่แต่ละใบ\n'
					'3) เช็กผลการสื่อสารหลังประชุมถัดไปว่าความร่วมมือดีขึ้นหรือไม่'
				)
			return (
				'แนวทางนำไปใช้\n'
				'1) เลือกงานสำคัญสูงสุด 1 งาน แล้วแบ่งเป็นขั้นตอนย่อยที่ทำได้ทันที\n'
				'2) ไพ่กลับหัวให้ตีความเป็นจุดคอขวด เช่น การสื่อสารไม่ชัด หรือการตัดสินใจล่าช้า\n'
				'3) กำหนดตัวชี้วัดภายใน 7 วัน เพื่อวัดว่างานคืบหน้าจริงหรือไม่'
			)
		if question_category == Reading.CATEGORY_FINANCE:
			if question_subcategory == Reading.SUBCATEGORY_FINANCE_INVESTMENT:
				return (
					'แนวทางนำไปใช้\n'
					'1) กำหนดระดับความเสี่ยงสูงสุดที่รับได้ก่อนตัดสินใจลงทุน\n'
					'2) ไพ่กลับหัวให้ตีความเป็นจุดที่ข้อมูลยังไม่พอหรืออคติที่ต้องระวัง\n'
					'3) ตั้งเงื่อนไขเข้า/ออกให้ชัดก่อนลงเงินจริง'
				)
			if question_subcategory == Reading.SUBCATEGORY_FINANCE_SAVING:
				return (
					'แนวทางนำไปใช้\n'
					'1) ตัดรายจ่ายที่ไม่จำเป็น 1 รายการทันที และย้ายเงินไปกองออม\n'
					'2) ตั้งงบรายสัปดาห์พร้อมเพดานใช้จ่ายชัดเจน\n'
					'3) ติดตาม 14 วันว่าเงินคงเหลือปลายสัปดาห์ดีขึ้นหรือไม่'
				)
			return (
				'แนวทางนำไปใช้\n'
				'1) จดกระแสเงินสดรับ-จ่ายจริงของสัปดาห์นี้ แล้วหา 1 ค่าใช้จ่ายที่ลดได้\n'
				'2) ไพ่กลับหัวสะท้อนความเสี่ยงที่มองข้าม ให้ตั้งกติกาก่อนใช้เงินก้อน\n'
				'3) วางเป้าหมายการเงินระยะสั้น 1 เป้า พร้อมเดดไลน์ที่วัดผลได้'
			)
		return (
			'แนวทางนำไปใช้\n'
			'1) โฟกัส 1-2 ประเด็นจากธีมหลัก แล้วกำหนดการตัดสินใจที่ชัดเจนภายใน 7 วัน\n'
			'2) ไพ่กลับหัวแต่ละใบให้ถามตัวเองว่า "อะไรที่ยังไม่ยอมรับ" หรือ "อะไรที่ยังไม่ลงมือ"\n'
			'3) ทบทวนผลลัพธ์หลังลงมือจริง แล้วกลับมาอัปเดต Journal เพื่อเพิ่มความแม่นของการอ่านครั้งถัดไป'
		)

	if question_category == Reading.CATEGORY_LOVE:
		if question_subcategory == Reading.SUBCATEGORY_LOVE_SINGLE:
			return (
				'Action plan\n'
				'1) Define 3 must-haves and 1 non-negotiable for new connections.\n'
				'2) Use reversed cards as early red-flag filters before emotional investment.\n'
				'3) Observe consistency across real interactions, not promises.'
			)
		if question_subcategory == Reading.SUBCATEGORY_LOVE_TALKING:
			return (
				'Action plan\n'
				'1) Initiate one clear conversation about expectations.\n'
				'2) Measure action consistency for 7 days.\n'
				'3) If signals are mixed, set boundaries to reduce ambiguity.'
			)
		return (
			'Action plan\n'
			'1) Name one relationship need and communicate it clearly within 48 hours.\n'
			'2) Use reversed cards as mirrors for old wounds or unclear expectations; set one healthy boundary.\n'
			'3) Reassess after a real conversation: is the connection becoming safer and clearer?'
		)
	if question_category == Reading.CATEGORY_WORK:
		if question_subcategory == Reading.SUBCATEGORY_WORK_CHANGE:
			return (
				'Action plan\n'
				'1) Compare current role vs target role across 3 core dimensions.\n'
				'2) Read reversed cards as transition risks you must de-risk first.\n'
				'3) Set a decision deadline and explicit criteria.'
			)
		if question_subcategory == Reading.SUBCATEGORY_WORK_TEAM:
			return (
				'Action plan\n'
				'1) Pick one team tension and prepare a non-blaming message.\n'
				'2) Separate controllable vs uncontrollable factors from each card.\n'
				'3) Re-check collaboration quality after the next key meeting.'
			)
		return (
			'Action plan\n'
			'1) Choose one highest-impact task and break it into immediate executable steps.\n'
			'2) Treat reversed cards as bottlenecks: unclear communication, delayed decisions, or misalignment.\n'
			'3) Set a 7-day metric to verify tangible progress.'
		)
	if question_category == Reading.CATEGORY_FINANCE:
		if question_subcategory == Reading.SUBCATEGORY_FINANCE_INVESTMENT:
			return (
				'Action plan\n'
				'1) Define your maximum acceptable risk before any capital allocation.\n'
				'2) Treat reversed cards as missing-data warnings and bias checks.\n'
				'3) Set entry/exit rules before execution.'
			)
		if question_subcategory == Reading.SUBCATEGORY_FINANCE_SAVING:
			return (
				'Action plan\n'
				'1) Cut one low-value expense now and redirect it to savings.\n'
				'2) Run a strict weekly spending cap.\n'
				'3) Check net week-end balance improvement over 14 days.'
			)
		return (
			'Action plan\n'
			'1) Track real inflow/outflow this week and cut one low-value expense.\n'
			'2) Read reversed cards as overlooked financial risk; define one pre-spending rule.\n'
			'3) Set one measurable short-term money goal with a deadline.'
		)
	return (
		'Action plan\n'
		'1) Pick 1-2 core themes and define a concrete decision within 7 days.\n'
		'2) For each reversed card, ask: what am I avoiding, and what is one corrective step?\n'
		'3) Review outcomes in your Journal to calibrate and improve future readings.'
	)


def build_confidence_indicator(reading, reading_cards):
	lang = get_language() or 'en'
	is_th = lang.startswith('th')

	if not reading_cards:
		return {
			'score': 0,
			'level': _('Low'),
			'profile': _('Soft'),
			'balance_score': 0,
			'coherence_score': 0,
			'depth_score': 0,
			'formula_hint': _('Confidence = weighted card balance + theme coherence + spread depth.'),
			'tooltip_text': _('Weighted formula based on spread size. Small spreads are softened, large spreads are intensified.'),
			'insight': _('Not enough cards to evaluate confidence.'),
		}

	total_cards = len(reading_cards)
	orientation_counts = Counter(rc.orientation for rc in reading_cards)
	up_count = orientation_counts.get(ReadingCard.ORIENTATION_UPRIGHT, 0)
	rev_count = orientation_counts.get(ReadingCard.ORIENTATION_REVERSED, 0)
	balance_score = max(0.0, 1 - abs(up_count - rev_count) / total_cards)

	keyword_pool = []
	for rc in reading_cards:
		keyword_pool.extend(_pick_keywords(rc, is_th))
	keyword_counts = Counter(keyword_pool)
	top_keyword_count = keyword_counts.most_common(1)[0][1] if keyword_counts else 0
	keyword_alignment = top_keyword_count / total_cards if total_cards else 0

	minor_suits = [rc.card.suit for rc in reading_cards if rc.card.arcana_type == Card.ARCANA_MINOR and rc.card.suit]
	if minor_suits:
		dominant_suit_count = Counter(minor_suits).most_common(1)[0][1]
		suit_focus = dominant_suit_count / len(minor_suits)
	else:
		suit_focus = 0.5

	coherence_score = min(1.0, (keyword_alignment * 0.6) + (suit_focus * 0.4))
	depth_score = min(1.0, total_cards / 10)

	if total_cards <= 3:
		profile = _('Soft')
		weights = (0.35, 0.45, 0.20)
		neutral_pull = 0.22
		amplify = 1.0
	elif total_cards <= 5:
		profile = _('Standard')
		weights = (0.4, 0.45, 0.15)
		neutral_pull = 0.0
		amplify = 1.0
	else:
		profile = _('Intense')
		weights = (0.5, 0.35, 0.15)
		neutral_pull = 0.0
		amplify = 1.18

	raw_score = ((balance_score * weights[0]) + (coherence_score * weights[1]) + (depth_score * weights[2])) * 100
	if neutral_pull:
		raw_score = (raw_score * (1 - neutral_pull)) + (50 * neutral_pull)
	centered = 50 + ((raw_score - 50) * amplify)
	overall_score = max(0, min(100, round(centered)))

	if overall_score >= 75:
		level = _('High')
	elif overall_score >= 50:
		level = _('Medium')
	else:
		level = _('Low')

	if is_th:
		insight = (
			f"ความชัดของการอ่านมาจากสมดุลไพ่ {round(balance_score * 100)}% "
			f"ความสอดคล้องธีม {round(coherence_score * 100)}% และความลึกของสเปรด {round(depth_score * 100)}% "
			f"(โหมด {profile})"
		)
		formula_hint = 'สูตร: สมดุลไพ่ + ความสอดคล้องธีม + ความลึกของสเปรด (ปรับความเข้มตามจำนวนไพ่)'
		tooltip_text = (
			'ระบบนี้ถ่วงน้ำหนัก 3 ส่วน: สมดุลไพ่, ธีมที่ไปในทิศทางเดียวกัน, และความลึกของจำนวนไพ่. '
			'สเปรดเล็กจะผ่อนผลลัพธ์ให้นุ่มขึ้น ส่วนสเปรดใหญ่จะขยายความชัดให้เข้มขึ้น.'
		)
	else:
		insight = (
			f"Reading clarity is driven by card balance ({round(balance_score * 100)}%) "
			f"theme coherence ({round(coherence_score * 100)}%), and spread depth ({round(depth_score * 100)}%) "
			f"in {profile} mode."
		)
		formula_hint = 'Formula: card balance + theme coherence + spread depth, with spread-size intensity adjustment.'
		tooltip_text = (
			'This score blends three factors: card balance, shared thematic coherence, and spread depth. '
			'Smaller spreads are softened toward neutral while larger spreads amplify clarity signals.'
		)

	return {
		'score': overall_score,
		'level': level,
		'profile': profile,
		'balance_score': round(balance_score * 100),
		'coherence_score': round(coherence_score * 100),
		'depth_score': round(depth_score * 100),
		'formula_hint': formula_hint,
		'tooltip_text': tooltip_text,
		'insight': insight,
	}


def build_summary(reading, reading_cards):
	lang = get_language() or 'en'
	is_th = lang.startswith('th')

	if not reading_cards:
		return _('This reading has no cards yet. Start with a spread to generate an interpretation summary.')

	orientation_counts = Counter(rc.orientation for rc in reading_cards)
	major_count = sum(1 for rc in reading_cards if rc.card.arcana_type == Card.ARCANA_MAJOR)
	minor_suits = [rc.card.suit for rc in reading_cards if rc.card.arcana_type == Card.ARCANA_MINOR and rc.card.suit]
	suit_counts = Counter(minor_suits)
	keyword_pool = []

	position_lines = []
	for rc in reading_cards:
		position_name = _(rc.position.position_name)
		orientation_label = _('Reversed') if rc.orientation == ReadingCard.ORIENTATION_REVERSED else _('Upright')
		meaning_excerpt = _first_sentence(_pick_meaning(rc, is_th))
		position_lines.append(f"- {position_name}: {rc.card.name} ({orientation_label}) - {meaning_excerpt}")
		keyword_pool.extend(_pick_keywords(rc, is_th)[:2])

	deduped_keywords = list(dict.fromkeys(keyword_pool))
	primary_themes = ', '.join(deduped_keywords[:6]) if deduped_keywords else (_('change and reflection') if not is_th else 'การเปลี่ยนแปลงและการทบทวน')
	if suit_counts:
		dominant_suit, _count = suit_counts.most_common(1)[0]
		suit_map_en = {
			'cups': 'emotions and relationships',
			'wands': 'motivation and action',
			'swords': 'thinking and decisions',
			'pentacles': 'practical and financial matters',
		}
		suit_map_th = {
			'cups': 'อารมณ์และความสัมพันธ์',
			'wands': 'แรงผลักดันและการลงมือ',
			'swords': 'ความคิดและการตัดสินใจ',
			'pentacles': 'เรื่องงาน การเงิน และความมั่นคง',
		}
		dominant_suit_text = suit_map_th.get(dominant_suit, dominant_suit) if is_th else suit_map_en.get(dominant_suit, dominant_suit)
	else:
		dominant_suit_text = 'major life lessons' if not is_th else 'บทเรียนภาพใหญ่ของชีวิต'

	up_count = orientation_counts.get(ReadingCard.ORIENTATION_UPRIGHT, 0)
	rev_count = orientation_counts.get(ReadingCard.ORIENTATION_REVERSED, 0)
	question_lens = _resolve_question_lens(reading.question_category, reading.question_subcategory, is_th)

	if is_th:
		overview = (
			f"ภาพรวมคำถาม \"{reading.question}\" ในสเปรด {_(reading.spread.name)} บ่งชี้ธีมหลักคือ {primary_themes}. "
			f"น้ำหนักของการอ่านเทไปทาง {dominant_suit_text} และมีไพ่เมเจอร์ {major_count}/{len(reading_cards)} ใบ"
		)
		category_note = (
			f"หมวดคำถาม: {reading.get_question_category_display()}\n"
			f"หมวดย่อย: {reading.get_question_subcategory_display()}\n{question_lens}"
		)
		balance = (
			f"สมดุลพลังงาน: ไพ่ตั้งตรง {up_count} ใบ และไพ่กลับหัว {rev_count} ใบ. "
			"ไพ่ตั้งตรงสะท้อนโอกาสที่พร้อมเดินหน้า ส่วนไพ่กลับหัวชี้จุดที่ต้องปรับมุมมองหรือแก้คอขวดก่อน"
		)
	else:
		overview = (
			f"For your question \"{reading.question}\" in the {_(reading.spread.name)} spread, the central themes are {primary_themes}. "
			f"The reading leans toward {dominant_suit_text} with {major_count}/{len(reading_cards)} Major Arcana cards."
		)
		category_note = (
			f"Question category: {reading.get_question_category_display()}\n"
			f"Subcategory: {reading.get_question_subcategory_display()}\n{question_lens}"
		)
		balance = (
			f"Energy balance: {up_count} upright and {rev_count} reversed cards. "
			"Upright cards show forward momentum, while reversed cards highlight bottlenecks that need reframing or cleanup."
		)

	action = _build_action_plan(reading.question_category, reading.question_subcategory, is_th)
	position_block = "Card-by-card synthesis\n" + "\n".join(position_lines) if not is_th else "สรุปทีละตำแหน่ง\n" + "\n".join(position_lines)

	return "\n\n".join([overview, category_note, balance, position_block, action])


def _subcategory_choices_for_template():
	choice_label_map = {value: str(label) for value, label in Reading.QUESTION_SUBCATEGORY_CHOICES}
	mapped = {}
	for category, sub_ids in Reading.CATEGORY_SUBCATEGORY_MAP.items():
		mapped[category] = [{'value': sub_id, 'label': choice_label_map.get(sub_id, sub_id)} for sub_id in sub_ids]
	return mapped


@login_required
@require_training_mode
def card_input_view(request, spread_id):
	spread = get_object_or_404(Spread.objects.prefetch_related('positions'), pk=spread_id)
	positions = list(spread.positions.all())

	if not positions:
		messages.error(request, _('This spread has no positions configured yet.'))
		return redirect('select_spread')

	question_form = ReadingQuestionForm(request.POST or None)
	selected_cards = {}
	selected_orientations = {}
	for position in positions:
		selected_cards[position.id] = (request.POST.get(f'card_{position.id}', '') if request.method == 'POST' else '')
		selected_orientations[position.id] = request.POST.get(f'orientation_{position.id}', ReadingCard.ORIENTATION_UPRIGHT)
		position.selected_card_id = selected_cards[position.id]
		position.selected_orientation = selected_orientations[position.id]

	if request.method == 'POST' and question_form.is_valid():
		if is_limited(request, 'reading-create', limit=20, window=60):
			messages.error(request, _('Too many reading attempts. Please wait a minute and try again.'))
			logger.warning('Reading creation rate limit triggered')
			return redirect(request.path)

		missing_positions = [position for position in positions if not request.POST.get(f'card_{position.id}')]
		if missing_positions:
			messages.error(request, _('Please select a card for every spread position before saving.'))
			logger.info('Reading save blocked due to missing positions for user %s', request.user.id)
		else:
			reading = Reading.objects.create(
				user=request.user,
				question=question_form.cleaned_data['question'],
				question_category=question_form.cleaned_data['question_category'],
				question_subcategory=question_form.cleaned_data['question_subcategory'],
				spread=spread,
			)

			for position in positions:
				card_id = request.POST.get(f'card_{position.id}')
				orientation = request.POST.get(f'orientation_{position.id}', ReadingCard.ORIENTATION_UPRIGHT)
				uploaded_photo = request.FILES.get(f'photo_{position.id}')

				ReadingCard.objects.create(
					reading=reading,
					card_id=card_id,
					position=position,
					orientation=orientation,
					uploaded_photo=uploaded_photo,
				)

			messages.success(request, _('Cards saved. Start your training interpretation now.'))
			logger.info('Reading %s created by user %s with %s cards', reading.id, request.user.id, len(positions))
			return redirect('training_mode', reading_id=reading.id)

	context = {
		'spread': spread,
		'positions': positions,
		'cards': Card.objects.all(),
		'question_form': question_form,
		'orientation_choices': ReadingCard.ORIENTATION_CHOICES,
		'question_subcategory_map_json': _subcategory_choices_for_template(),
		'selected_cards': selected_cards,
		'selected_orientations': selected_orientations,
	}
	return render(request, 'card_input.html', context)


@login_required
@require_training_mode
def training_mode_view(request, reading_id):
	reading = get_object_or_404(
		Reading.objects.select_related('spread').prefetch_related('reading_cards__card', 'reading_cards__position'),
		pk=reading_id,
		user=request.user,
	)
	reading_cards = list(reading.reading_cards.all())
	reveal_meanings = request.GET.get('reveal') == '1'

	journal_entry = JournalEntry.objects.filter(reading=reading, user=request.user).first()
	initial = {}
	if journal_entry:
		initial = {
			'user_interpretation': journal_entry.user_interpretation,
			'reflection': journal_entry.reflection,
		}

	form = TrainingModeForm(request.POST or None, initial=initial)

	if request.method == 'POST' and form.is_valid():
		journal_entry, _ = JournalEntry.objects.update_or_create(
			reading=reading,
			user=request.user,
			defaults={
				'user_interpretation': form.cleaned_data['user_interpretation'],
				'reflection': form.cleaned_data['reflection'],
			},
		)

		if 'save_reveal' in request.POST:
			messages.info(request, _('Your interpretation is saved. Meanings are now revealed for comparison.'))
			return redirect(f"/readings/{reading.id}/training/?reveal=1")

		messages.success(request, _('Draft saved in Tarot Journal.'))
		return redirect('training_mode', reading_id=reading.id)

	context = {
		'reading': reading,
		'reading_cards': reading_cards,
		'form': form,
		'reveal_meanings': reveal_meanings,
		'summary': build_summary(reading, reading_cards) if reveal_meanings else '',
		'confidence': build_confidence_indicator(reading, reading_cards) if reveal_meanings else None,
	}
	return render(request, 'training_mode.html', context)


@login_required
@require_training_mode
def reading_result_view(request, reading_id):
	reading = get_object_or_404(
		Reading.objects.select_related('spread').prefetch_related('reading_cards__card', 'reading_cards__position'),
		pk=reading_id,
		user=request.user,
	)
	reading_cards = list(reading.reading_cards.all())
	summary = build_summary(reading, reading_cards)

	return render(
		request,
		'reading_result.html',
		{
			'reading': reading,
			'reading_cards': reading_cards,
			'summary': summary,
			'confidence': build_confidence_indicator(reading, reading_cards),
		},
	)
