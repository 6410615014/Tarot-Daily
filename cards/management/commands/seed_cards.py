from django.core.management.base import BaseCommand

from cards.models import Card


class Command(BaseCommand):
    help = 'Seed 78 tarot cards (22 Major Arcana + 56 Minor Arcana).'

    def handle(self, *args, **options):
        major_arcana = [
            ('The Fool', 'เดอะ ฟูล', 'RWS_Tarot_00_Fool.jpg'),
            ('The Magician', 'เดอะ เมจิเชียน', 'RWS_Tarot_01_Magician.jpg'),
            ('The High Priestess', 'เดอะ ไฮ พรีสเตส', 'RWS_Tarot_02_High_Priestess.jpg'),
            ('The Empress', 'ดิ เอ็มเพรส', 'RWS_Tarot_03_Empress.jpg'),
            ('The Emperor', 'ดิ เอ็มเพอเรอร์', 'RWS_Tarot_04_Emperor.jpg'),
            ('The Hierophant', 'เดอะ ไฮเอโรแฟนต์', 'RWS_Tarot_05_Hierophant.jpg'),
            ('The Lovers', 'เดอะ เลิฟเวอร์ส', 'RWS_Tarot_06_Lovers.jpg'),
            ('The Chariot', 'เดอะ แชริออต', 'RWS_Tarot_07_Chariot.jpg'),
            ('Strength', 'สเตร็งธ์', 'RWS_Tarot_08_Strength.jpg'),
            ('The Hermit', 'เดอะ เฮอร์มิท', 'RWS_Tarot_09_Hermit.jpg'),
            ('Wheel of Fortune', 'วีล ออฟ ฟอร์จูน', 'RWS_Tarot_10_Wheel_of_Fortune.jpg'),
            ('Justice', 'จัสทิซ', 'RWS_Tarot_11_Justice.jpg'),
            ('The Hanged Man', 'เดอะ แฮงด์ แมน', 'RWS_Tarot_12_Hanged_Man.jpg'),
            ('Death', 'เดธ', 'RWS_Tarot_13_Death.jpg'),
            ('Temperance', 'เทมเพอแรนซ์', 'RWS_Tarot_14_Temperance.jpg'),
            ('The Devil', 'เดอะ เดวิล', 'RWS_Tarot_15_Devil.jpg'),
            ('The Tower', 'เดอะ ทาวเวอร์', 'RWS_Tarot_16_Tower.jpg'),
            ('The Star', 'เดอะ สตาร์', 'RWS_Tarot_17_Star.jpg'),
            ('The Moon', 'เดอะ มูน', 'RWS_Tarot_18_Moon.jpg'),
            ('The Sun', 'เดอะ ซัน', 'RWS_Tarot_19_Sun.jpg'),
            ('Judgement', 'จัดจ์เมนต์', 'RWS_Tarot_20_Judgement.jpg'),
            ('The World', 'เดอะ เวิลด์', 'RWS_Tarot_21_World.jpg'),
        ]

        suits = ['cups', 'pentacles', 'swords', 'wands']
        ranks = [
            'Ace', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven',
            'Eight', 'Nine', 'Ten', 'Page', 'Knight', 'Queen', 'King',
        ]

        rank_thai = {
            'Ace': 'เอซ',
            'Two': 'ทู',
            'Three': 'ทรี',
            'Four': 'โฟร์',
            'Five': 'ไฟว์',
            'Six': 'ซิกซ์',
            'Seven': 'เซเว่น',
            'Eight': 'เอท',
            'Nine': 'ไนน์',
            'Ten': 'เท็น',
            'Page': 'เพจ',
            'Knight': 'ไนท์',
            'Queen': 'ควีน',
            'King': 'คิง',
        }

        suit_thai = {
            'cups': 'คัพส์',
            'pentacles': 'เพนทาเคิลส์',
            'swords': 'ซอร์ดส์',
            'wands': 'วานด์ส',
        }

        suit_theme_thai = {
            'cups': 'อารมณ์',
            'pentacles': 'การเงิน',
            'swords': 'ความคิด',
            'wands': 'พลังขับเคลื่อน',
        }

        suit_file = {
            'cups': 'Cups',
            'pentacles': 'Pents',
            'swords': 'Swords',
            'wands': 'Wands',
        }

        created_count = 0
        updated_count = 0

        for number, (name, thai_pronunciation, file_name) in enumerate(major_arcana):
            defaults = {
                'arcana_type': Card.ARCANA_MAJOR,
                'suit': '',
                'number': number,
                'thai_pronunciation': thai_pronunciation,
                'keywords': 'transformation, awareness, growth',
                'keywords_th': 'การเปลี่ยนแปลง, การตระหนักรู้, การเติบโต',
                'meaning_upright': f'{name} upright suggests confidence, clarity, and conscious progress in your path.',
                'meaning_upright_th': f'{name} ไพ่ตั้งตรงบ่งบอกถึงความชัดเจน ความมั่นใจ และการก้าวหน้าอย่างมีสติในเส้นทางของคุณ',
                'meaning_reversed': f'{name} reversed indicates inner blocks, delays, or a lesson that needs reflection.',
                'meaning_reversed_th': f'{name} ไพ่กลับหัวสะท้อนอุปสรรคภายใน ความล่าช้า หรือบทเรียนที่ต้องทบทวนอย่างจริงจัง',
                'image_url': f'https://commons.wikimedia.org/wiki/Special:FilePath/{file_name}',
            }
            _, created = Card.objects.update_or_create(name=name, defaults=defaults)
            created_count += int(created)
            updated_count += int(not created)

        rank_number_map = {
            'Ace': 1,
            'Two': 2,
            'Three': 3,
            'Four': 4,
            'Five': 5,
            'Six': 6,
            'Seven': 7,
            'Eight': 8,
            'Nine': 9,
            'Ten': 10,
            'Page': 11,
            'Knight': 12,
            'Queen': 13,
            'King': 14,
        }

        for suit in suits:
            for rank in ranks:
                name = f'{rank} of {suit.title()}'
                thai_pronunciation = f"{rank_thai[rank]} ออฟ {suit_thai[suit]}"
                file_name = f"{suit_file[suit]}{rank_number_map[rank]:02d}.jpg"
                defaults = {
                    'arcana_type': Card.ARCANA_MINOR,
                    'suit': suit,
                    'number': rank_number_map[rank],
                    'thai_pronunciation': thai_pronunciation,
                    'keywords': f'{suit}, {rank.lower()}, balance',
                    'keywords_th': f"{suit_theme_thai[suit]}, {rank_thai[rank]}, ความสมดุล",
                    'meaning_upright': f'{name} upright points to practical momentum and skillful handling of current situations.',
                    'meaning_upright_th': f'{name} ไพ่ตั้งตรงสื่อถึงจังหวะที่ดี การลงมืออย่างมั่นคง และการจัดการสถานการณ์ได้อย่างเหมาะสม',
                    'meaning_reversed': f'{name} reversed highlights imbalance, hesitation, or a need to reset priorities.',
                    'meaning_reversed_th': f'{name} ไพ่กลับหัวเน้นถึงความไม่สมดุล ความลังเล หรือความจำเป็นในการจัดลำดับความสำคัญใหม่',
                    'image_url': f'https://commons.wikimedia.org/wiki/Special:FilePath/{file_name}',
                }
                _, created = Card.objects.update_or_create(name=name, defaults=defaults)
                created_count += int(created)
                updated_count += int(not created)

        self.stdout.write(self.style.SUCCESS(f'Seed completed. Created: {created_count}, Updated: {updated_count}'))