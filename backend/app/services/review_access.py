"""Invitation policy activated only by the isolated review entry point."""
import json
import secrets

_invited: frozenset[str] = frozenset()


def active():
    return bool(_invited)


def invited(email):
    return email in _invited


def reviewer(user):
    return user.role == 'student' and user.email_verified_at is not None and invited(user.email)


def seed_profile(db, user):
    """Called in the registration transaction, never on a later login."""
    from app.models import Import, UserImport, utcnow
    from app.services.student_examples import example_results

    groups, average, credits = example_results('practice', 'WiSe 2024/25', 'WiSe 2026/27')
    item = Import(
        pdf_sha256=secrets.token_hex(32), source='synthetic', parser_version='review-v1',
        degree_program_raw='Wirtschaftsinformatik', degree_program_key='wi',
        overall_grade=average, overall_credits=credits, status='success',
        last_uploaded_at=utcnow(), stats_total_rows=len(groups), stats_saved_rows=len(groups),
        parsed_modules_json=json.dumps({'format': 'legacy_module_groups', 'groups': groups}),
    )
    db.add(item)
    db.flush()
    db.add(UserImport(user_id=user.id, import_id=item.id))
