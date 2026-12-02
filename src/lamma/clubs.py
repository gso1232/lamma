"""Club profile rules."""

from .db import transaction


class ProfileError(Exception):
    """A club profile update could not be applied."""


def update_profile(db, admin_club_id, club_id, tagline, blurb):
    """Update a club's public text when the admin is responsible for it."""
    if admin_club_id != club_id:
        raise ProfileError("You can only edit your own club.")
    if not blurb.strip():
        raise ProfileError("A description is required")

    with transaction(db):
        db.execute(
            "UPDATE clubs SET tagline = ?, blurb = ? WHERE id = ?",
            (tagline, blurb, club_id),
        )
