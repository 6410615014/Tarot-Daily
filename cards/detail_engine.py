from __future__ import annotations

from dataclasses import dataclass


@dataclass
class CardDetailContent:
    full_keywords: str
    symbolism: list[str]
    core_meaning: str
    life_situation: str
    personality: str
    education: str
    career: str
    finance: str
    love_single: str
    love_relationship: str
    summary: str


MAJOR_DATA_TH = {
    'The Fool': ('การเริ่มต้น, ความกล้า, อิสระ', ['หน้าผาและท้องฟ้าเปิดกว้าง', 'สุนัขคู่ใจที่เตือนสติ', 'ดอกกุหลาบขาวแทนความบริสุทธิ์']),
    'The Magician': ('การลงมือ, ทักษะ, การแปลงศักยภาพเป็นผลลัพธ์', ['โต๊ะเครื่องมือครบทั้ง 4 ธาตุ', 'สัญลักษณ์อนันต์เหนือศีรษะ', 'มือชี้ฟ้าและชี้ดิน']),
    'The High Priestess': ('สัญชาตญาณ, ความลับ, ปัญญาภายใน', ['เสา B/J แทนขั้วตรงข้าม', 'ม่านทับทิมซ่อนความจริง', 'พระจันทร์เสี้ยวที่เท้า']),
    'The Empress': ('ความอุดมสมบูรณ์, การดูแล, ความงอกงาม', ['ทุ่งข้าวสาลีและธรรมชาติ', 'มงกุฎดาว 12 ดวง', 'บัลลังก์ที่มั่นคง']),
    'The Emperor': ('โครงสร้าง, วินัย, ภาวะผู้นำ', ['ภูเขาหินแข็ง', 'บัลลังก์รูปแกะ', 'คทาและลูกโลก']),
    'The Hierophant': ('จารีต, ระบบคุณค่า, ครู/เมนเทอร์', ['นักบวชและสาวกสองคน', 'กุญแจไขว้', 'พิธีกรรมและกฎระเบียบ']),
    'The Lovers': ('การเลือก, ความสัมพันธ์, ความสอดคล้อง', ['ชายหญิงและเทวทูต', 'ต้นไม้แห่งความรู้', 'ภูเขาด้านหลัง']),
    'The Chariot': ('เจตจำนง, การควบคุมทิศทาง, ชัยชนะ', ['รถศึก', 'สฟิงซ์สีขาว-ดำ', 'ดาวบนมงกุฎ']),
    'Strength': ('พลังภายใน, ความอ่อนโยนที่ทรงพลัง, ความอดทน', ['หญิงเปิดปากสิงโต', 'สัญลักษณ์อนันต์', 'ท่ายืนมั่นคง']),
    'The Hermit': ('การค้นหาตัวเอง, ปัญญา, การถอยเพื่อมองภาพใหญ่', ['โคมไฟ', 'ไม้เท้า', 'ยอดเขา']),
    'Wheel of Fortune': ('วัฏจักร, โอกาส, จุดเปลี่ยน', ['วงล้อและตัวอักษร', 'สิ่งมีชีวิตทั้ง 4 มุม', 'การหมุนขึ้นลง']),
    'Justice': ('ความยุติธรรม, ความรับผิดชอบ, เหตุและผล', ['ดาบตรง', 'ตาชั่ง', 'ผ้าคลุมแดง']),
    'The Hanged Man': ('การปล่อยวาง, มุมมองใหม่, การหยุดเพื่อเข้าใจ', ['ท่าห้อยกลับหัว', 'รัศมีรอบศีรษะ', 'ขาขัดเป็นเลข 4']),
    'Death': ('การสิ้นสุดเพื่อเริ่มใหม่, การเปลี่ยนผ่าน, การปล่อยของเก่า', ['นักขี่ม้าชุดดำ', 'ดวงอาทิตย์ขึ้นใหม่', 'บุคคลหลายสถานะ']),
    'Temperance': ('สมดุล, การผสมผสาน, การเยียวยา', ['ถ่ายน้ำระหว่างถ้วย', 'เท้าบนน้ำและพื้นดิน', 'ทางสู่ภูเขา']),
    'The Devil': ('พันธนาการ, ความยึดติด, เงาด้านใน', ['โซ่ที่ปลดได้', 'รูปแบบความกลัว', 'แท่นยึดติด']),
    'The Tower': ('การพังทลายของภาพลวง, ความจริงฉับพลัน, รีเซ็ต', ['สายฟ้าฟาดหอคอย', 'มงกุฎกระเด็น', 'คนตกจากหอ']),
    'The Star': ('ความหวัง, การฟื้นตัว, แรงบันดาลใจ', ['หญิงเทน้ำสองทาง', 'ดาวใหญ่และดาวเล็ก', 'ท้องฟ้าเปิด']),
    'The Moon': ('จิตใต้สำนึก, ความไม่ชัดเจน, ความฝัน', ['หมาป่ากับสุนัข', 'กุ้งเครย์ฟิชจากน้ำ', 'เส้นทางกลางคืน']),
    'The Sun': ('ความชัดเจน, ความสำเร็จ, พลังชีวิต', ['ดวงอาทิตย์สว่าง', 'เด็กขี่ม้าขาว', 'ดอกทานตะวัน']),
    'Judgement': ('การตื่นรู้, การทบทวน, การตอบรับเสียงเรียก', ['เทวทูตเป่าแตร', 'ผู้คนลุกขึ้น', 'การปลดเปลื้องอดีต']),
    'The World': ('ความสมบูรณ์, การปิดรอบ, การบูรณาการ', ['พวงมาลา', 'สิ่งมีชีวิต 4 มุม', 'การเต้นกลางกรอบ']),
}

SUIT_DATA_TH = {
    'cups': {
        'theme': 'อารมณ์ ความสัมพันธ์ และสัญชาตญาณ',
        'symbols': ['ถ้วยและน้ำ', 'คลื่น/แม่น้ำ', 'การให้-รับทางใจ'],
    },
    'pentacles': {
        'theme': 'ทรัพยากร การเงิน งาน และความมั่นคง',
        'symbols': ['เหรียญ/ดาวห้าแฉก', 'ผืนดิน/สวน', 'โครงสร้างที่จับต้องได้'],
    },
    'swords': {
        'theme': 'ความคิด การตัดสินใจ และความจริง',
        'symbols': ['ดาบ', 'ท้องฟ้า/ลม', 'ความชัดเจนและความขัดแย้ง'],
    },
    'wands': {
        'theme': 'แรงบันดาลใจ พลังขับเคลื่อน และการลงมือ',
        'symbols': ['คทา/ไม้เท้า', 'ไฟ', 'การเติบโตเชิงรุก'],
    },
}

RANK_DATA_TH = {
    1: ('การเริ่มต้น', 'พลังตั้งต้นที่ชัดเจน เหมาะกับการเริ่มสิ่งใหม่'),
    2: ('การประสาน', 'การชั่งน้ำหนักทางเลือกและสร้างความสมดุลเบื้องต้น'),
    3: ('การขยายผล', 'การร่วมมือและการเติบโตจากฐานเดิม'),
    4: ('การวางฐาน', 'การจัดระบบให้มั่นคงและป้องกันความเสี่ยง'),
    5: ('แรงเสียดทาน', 'บททดสอบที่บังคับให้ปรับตัว'),
    6: ('การฟื้นสมดุล', 'การเคลื่อนกลับสู่จังหวะที่ดีขึ้น'),
    7: ('การประเมิน', 'การทบทวนกลยุทธ์และยืนยันจุดยืน'),
    8: ('ความคืบหน้า', 'ความเร็วและการพัฒนาที่ต่อเนื่อง'),
    9: ('ความลึกซึ้ง', 'ใกล้สำเร็จ ต้องใช้วุฒิภาวะและความมั่นใจ'),
    10: ('การปิดรอบ', 'บทสรุปของวัฏจักร พร้อมบทเรียนก้อนใหญ่'),
    11: ('Page - ผู้เรียนรู้', 'พลังของผู้เริ่มสังเกต ทดลอง และรับสารใหม่'),
    12: ('Knight - ผู้ขับเคลื่อน', 'พลังของผู้ลงสนาม ทำให้เรื่องเดินหน้า'),
    13: ('Queen - ผู้หล่อเลี้ยง', 'พลังของการดูแล จัดการ และเข้าใจเชิงลึก'),
    14: ('King - ผู้กำกับทิศ', 'พลังของภาวะผู้นำและการตัดสินใจเชิงระบบ'),
}


def _minor_keywords(suit: str, rank: int) -> str:
    suit_words = {
        'cups': 'ความรู้สึก, ความสัมพันธ์, ความอ่อนโยน',
        'pentacles': 'งาน, การเงิน, ความมั่นคง',
        'swords': 'ตรรกะ, การตัดสินใจ, ความจริง',
        'wands': 'พลังใจ, ความกล้า, การลงมือ',
    }
    stage, _ = RANK_DATA_TH[rank]
    return f"{suit_words[suit]}, {stage}, การเติบโต" 


def build_card_detail_th(card) -> CardDetailContent:
    if card.arcana_type == 'major':
        keywords, symbols = MAJOR_DATA_TH.get(
            card.name,
            ('บทเรียนชีวิต, การตื่นรู้, การเปลี่ยนแปลง', ['สัญลักษณ์บุคคลหลัก', 'พื้นหลังของฉาก', 'เครื่องหมายเชิงจิตวิญญาณ']),
        )
        core = (
            f"{card.name} สื่อถึงบทเรียนสำคัญระดับชีวิต ไม่ใช่แค่เหตุการณ์รายวัน แต่เป็นจังหวะที่ชวนให้ปรับมุมมองและวางทิศทางใหม่อย่างมีสติ "
            f"เมื่อไพ่ใบนี้ปรากฏ มักมีประเด็นเชิงคุณค่า ความเชื่อ และเส้นทางระยะยาวเข้ามาเกี่ยวข้อง"
        )
    else:
        suit_info = SUIT_DATA_TH[card.suit]
        stage, stage_meaning = RANK_DATA_TH[card.number]
        keywords = _minor_keywords(card.suit, card.number)
        symbols = [
            *suit_info['symbols'],
            f"ลำดับไพ่สะท้อนช่วงของเรื่อง: {stage}",
            stage_meaning,
        ]
        core = (
            f"{card.name} เน้นเรื่อง {suit_info['theme']} ในระดับชีวิตประจำวัน ไพ่ใบนี้มักสะท้อนสถานการณ์ที่ต้องจัดการจริง "
            f"โดยคีย์สำคัญอยู่ที่ช่วง {stage} ซึ่งหมายถึง {stage_meaning.lower()}"
        )

    life_situation = (
        "ในสถานการณ์ทั่วไป ไพ่ใบนี้มักชี้ให้เห็นบริบทที่ต้องตัดสินใจอย่างมีสติและไม่รีบร้อนเกินไป "
        "หากอยู่ช่วงเริ่มต้น ควรวางกรอบให้ชัดก่อนลงมือ หากอยู่ช่วงเปลี่ยนผ่าน ควรยอมรับข้อมูลใหม่และปรับแผนอย่างยืดหยุ่น"
    )
    personality = (
        "เชิงบุคลิกภาพ ไพ่ใบนี้สะท้อนคนที่มีแกนคิดชัดในแบบของตัวเอง อาจเด่นด้านความรับผิดชอบหรือความรู้สึกที่ลึกเป็นพิเศษ "
        "จุดแข็งคือการรับมือแรงกดดันได้ดี จุดที่ต้องระวังคือการยึดติดกับมุมมองเดิมจนพลาดมุมใหม่"
    )
    education = (
        "ด้านการเรียน ไพ่แนะนำให้ตั้งเป้ารายสัปดาห์และวัดผลเป็นรอบสั้นๆ จะเห็นพัฒนาการชัดขึ้น "
        "หากมีความสับสนเรื่องคณะหรือทิศทาง ให้กลับมาดูแรงจูงใจหลักของตัวเองและวางแผนแบบเป็นขั้น"
    )
    career = (
        "ด้านการงาน ไพ่ใบนี้เน้นการจัดลำดับความสำคัญ งานที่คั่งค้างต้องแตกเป็นงานย่อยและกำหนดเส้นตายที่ทำได้จริง "
        "หากกำลังเปลี่ยนงานหรือรับโปรเจกต์ใหม่ จังหวะนี้ดีต่อการสร้างผลงานที่วัดผลได้ชัดเจน"
    )
    finance = (
        "ด้านการเงินควรเน้นวินัยมากกว่าความเสี่ยง ตั้งงบรายรับ-รายจ่ายให้ละเอียดและติดตามจริงทุกสัปดาห์ "
        "หากมีหนี้หรือภาระผ่อน ไพ่แนะนำให้ใช้แผนลดดอกและกันเงินสำรองก่อนลงทุนเสมอ"
    )
    love_single = (
        "สำหรับคนโสด ไพ่ใบนี้บอกว่าความรักจะชัดขึ้นเมื่อคุณชัดกับความต้องการของตัวเองก่อน "
        "เปิดใจได้ แต่ควรสังเกตความสม่ำเสมอของอีกฝ่ายมากกว่าคำพูดช่วงแรก"
    )
    love_relationship = (
        "สำหรับคนมีคู่ ไพ่สะท้อนว่าเรื่องสำคัญคือการสื่อสารให้ตรงประเด็นและรับฟังกันโดยไม่ตัดสินเร็ว "
        "หากมีความค้างคา ควรคุยทีละเรื่องและหาข้อตกลงที่เป็นรูปธรรม จะช่วยลดความตึงเครียดได้มาก"
    )
    summary = (
        "สรุปแล้ว ไพ่ใบนี้ไม่ได้บอกดีหรือร้ายแบบตายตัว แต่กำลังชี้บทเรียนว่าคุณควรขยับอย่างไรให้สอดคล้องกับความจริงของสถานการณ์ "
        "เมื่ออ่านร่วมกับบริบทคำถาม ให้ใช้คีย์เวิร์ดและสัญลักษณ์บนไพ่เป็นแผนที่ แล้วแปลงเป็นการกระทำเล็กๆ ที่ทำได้ทันที"
    )

    return CardDetailContent(
        full_keywords=keywords,
        symbolism=symbols,
        core_meaning=core,
        life_situation=life_situation,
        personality=personality,
        education=education,
        career=career,
        finance=finance,
        love_single=love_single,
        love_relationship=love_relationship,
        summary=summary,
    )


def build_card_detail_en(card) -> CardDetailContent:
    if card.arcana_type == 'major':
        core = (
            f"{card.name} points to a life-level archetype rather than a small day-to-day event. "
            "It usually appears when your values, direction, or identity are being refined."
        )
        keywords = card.keywords
        symbols = ['Central figure posture', 'Object in hand and surrounding icons', 'Background landscape and direction of movement']
    else:
        suit_theme = {
            'cups': 'emotions and relationships',
            'pentacles': 'resources and practical stability',
            'swords': 'mind and decisions',
            'wands': 'drive and creative action',
        }
        stage, stage_meaning = RANK_DATA_TH[card.number]
        core = (
            f"{card.name} emphasizes {suit_theme.get(card.suit, 'daily practical themes')} in a concrete context. "
            f"Its stage is {stage}, indicating {stage_meaning.lower()}."
        )
        keywords = card.keywords
        symbols = [
            f"Suit symbol emphasizes {suit_theme.get(card.suit, 'the central suit theme')}",
            f"Rank stage: {stage}",
            stage_meaning,
        ]

    return CardDetailContent(
        full_keywords=keywords,
        symbolism=symbols,
        core_meaning=core,
        life_situation='In general situations, this card asks for grounded choices, clear priorities, and realistic timing.',
        personality='As personality energy, it shows a person with a strong internal pattern: capable, focused, but sometimes rigid.',
        education='For study, this card supports structured planning, feedback loops, and consistent review.',
        career='For career, it highlights execution quality, role clarity, and measured ambition.',
        finance='For money, it favors budgeting discipline, risk awareness, and long-term consistency over shortcuts.',
        love_single='For singles, it encourages emotional honesty, clearer standards, and slower but healthier pacing.',
        love_relationship='For couples, it points to practical communication, explicit expectations, and shared decisions.',
        summary='Overall, this card invites practical awareness: read symbols, map themes to your context, and take one clear next step.',
    )
