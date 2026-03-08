# Tarot Training Platform

Production-style Django web application for practicing tarot interpretation.

## Stack
- Python 3.11+
- Django 5
- SQLite
- Bootstrap 5
- Vanilla JavaScript

## Project Apps
- `accounts` : authentication (register/login/profile)
- `cards` : tarot card library and daily card
- `spreads` : spread definitions and positions
- `readings` : reading workflow and training mode
- `journal` : reflection history

## Quick Start
1. Create and activate virtual environment.
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Run migrations:
   - `python manage.py makemigrations`
   - `python manage.py migrate`
4. Seed spreads and cards:
   - `python manage.py seed_spreads`
   - `python manage.py seed_cards`
5. Create admin user (optional):
   - `python manage.py createsuperuser`
6. Start server:
   - `python manage.py runserver`

## Main URLs
- `/` Home
- `/readings/start/` Select spread
- `/cards/library/` Card library
- `/cards/daily/` Daily tarot card
- `/journal/` Journal history
- `/accounts/register/` Register
- `/accounts/login/` Login

## Notes
- Card images are optional. Upload from Django admin in the `Card` model.
- Seed command generates 78 cards (22 major, 56 minor).
- Spread seed includes 1-card, 3-card, 5-card, and 10-card Celtic Cross layouts.
- Card library now includes Thai pronunciation (`thai_pronunciation`) and default card image URL (`image_url`).
- Default image URLs are from Wikimedia Commons `Special:FilePath` for Rider-Waite-Smith public-domain card files.

## Language Support (English/Thai)
- The app supports `English` and `Thai` using Django i18n.
- Use the language selector in the top navbar to switch language.
- Translation files are stored in `locale/th/LC_MESSAGES/django.po`.

If GNU gettext is installed:
- `python manage.py compilemessages`

If gettext is unavailable on Windows, you can compile with polib:
- `pip install polib`
- `python -c "import polib; po=polib.pofile(r'locale/th/LC_MESSAGES/django.po'); po.save_as_mofile(r'locale/th/LC_MESSAGES/django.mo')"`
