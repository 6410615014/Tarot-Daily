from django.core.management.base import BaseCommand

from spreads.models import Spread, SpreadPosition


class Command(BaseCommand):
    help = 'Seed default tarot spreads and positions.'

    def handle(self, *args, **options):
        spread_data = [
            {
                'name': '1 Card',
                'description': 'Single-card draw for focused guidance.',
                'positions': [
                    ('Current Energy', 'What is most relevant right now.'),
                ],
            },
            {
                'name': '3 Card Spread',
                'description': 'Classic past-present-future timeline.',
                'positions': [
                    ('Past', 'Influence from the recent past.'),
                    ('Present', 'Current situation and energy.'),
                    ('Future', 'Likely direction based on current momentum.'),
                ],
            },
            {
                'name': '5 Card Spread',
                'description': 'Situation, challenge, advice, external influence, outcome.',
                'positions': [
                    ('Situation', 'Core situation or context.'),
                    ('Challenge', 'Main obstacle to navigate.'),
                    ('Advice', 'Recommended perspective or action.'),
                    ('External Influence', 'Outside factors shaping events.'),
                    ('Outcome', 'Likely result if current path continues.'),
                ],
            },
            {
                'name': '10 Card Celtic Cross',
                'description': 'Deep multi-layer reading with internal and external dynamics.',
                'positions': [
                    ('Present', 'Current state of the matter.'),
                    ('Challenge', 'Crossing issue or immediate obstacle.'),
                    ('Distant Past', 'Old foundations behind the situation.'),
                    ('Recent Past', 'Recent events that led here.'),
                    ('Possible Outcome', 'Near-term trajectory.'),
                    ('Near Future', 'Immediate next phase.'),
                    ('Self', 'Your attitude and internal stance.'),
                    ('Environment', 'People or conditions around you.'),
                    ('Hopes/Fears', 'Emotional tension around the issue.'),
                    ('Final Outcome', 'Longer-term likely result.'),
                ],
            },
        ]

        for spread_item in spread_data:
            spread, _ = Spread.objects.update_or_create(
                name=spread_item['name'],
                defaults={
                    'description': spread_item['description'],
                    'number_of_cards': len(spread_item['positions']),
                },
            )

            SpreadPosition.objects.filter(spread=spread).delete()
            for idx, (position_name, description) in enumerate(spread_item['positions'], start=1):
                SpreadPosition.objects.create(
                    spread=spread,
                    position_number=idx,
                    position_name=position_name,
                    description=description,
                )

        self.stdout.write(self.style.SUCCESS('Spread seeding completed successfully.'))