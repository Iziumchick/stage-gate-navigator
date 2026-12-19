"""Separate ASGI entry point. Never imported by the normal application."""
import os
from app.services import institutional_email, review_access
from app.services.security import production


def configure():
    # Reject a normal production volume before importing app.db (creates tables).
    expected = {
        'APP_ORIGINS': 'https://test.study-navigator.de',
        'COOKIE_SECURE': 'true',
        'DATABASE_URL': 'sqlite:////data/review.db',
        'WI_CATALOG_PATH': '/data/review_catalog.json',
    }
    if (not production() or any(os.getenv(k) != v for k,v in expected.items())
            or os.getenv('ADMIN_EMAIL') or os.getenv('ADMIN_PASSWORD')
            or os.path.exists('/data/app.db')):
        raise RuntimeError('Review requires its own volume, database, HTTPS origin and no bootstrap admin.')
    addresses = frozenset(e.strip().lower() for e in os.getenv('REVIEW_EMAILS','').split(','))
    if any(not institutional_email.valid_mailbox(e) or not e.endswith('@oth-regensburg.de') for e in addresses):
        raise RuntimeError('Configure REVIEW_EMAILS with individual OTH staff addresses.')
    review_access._invited = addresses


configure()
from app.main import app
