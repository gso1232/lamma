import pytest

from lamma import clubs
from lamma.clubs import ProfileError


def test_an_admin_can_change_the_description(world):
    clubs.update_profile(
        world.db, "robotics", "robotics", tagline="We build robots", blurb="New text."
    )

    row = world.db.execute(
        "SELECT tagline, blurb FROM clubs WHERE id = 'robotics'"
    ).fetchone()
    assert (row["tagline"], row["blurb"]) == ("We build robots", "New text.")


def test_an_admin_can_only_edit_their_own_club(world):
    with pytest.raises(ProfileError, match=r"^You can only edit your own club\.$"):
        clubs.update_profile(world.db, "robotics", "debate", "Tagline", "New text.")


@pytest.mark.parametrize("blurb", ["", " "])
def test_a_club_profile_requires_a_description(world, blurb):
    with pytest.raises(ProfileError, match="^A description is required$"):
        clubs.update_profile(world.db, "robotics", "robotics", "Tagline", blurb)
