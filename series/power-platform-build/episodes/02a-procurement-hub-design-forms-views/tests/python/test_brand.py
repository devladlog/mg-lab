"""App header colours: every state pair at 4.5:1 or better (Learn asks makers to verify this), all from the shared brand."""
import pytest


def luminance(hex_colour):
    h = hex_colour.lstrip("#")
    ch = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in ch]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


@pytest.mark.parametrize("state", ["", "Hover", "Pressed", "Selected"])
def test_each_header_state_passes_aa(spec, state):
    h = spec["theme"]["appHeader"]
    bg = h["background" + state]
    fg = h["foreground" + state]
    assert contrast(bg, fg) >= 4.5, state


def test_each_header_state_differs_from_rest_as_learn_recommends(spec):
    h = spec["theme"]["appHeader"]
    assert len({h["background"], h["backgroundHover"], h["backgroundPressed"]}) == 3


def test_every_theme_colour_is_a_brand_colour(spec, brand):
    allowed = {v.upper() for v in brand["colors"].values()}
    colours = [spec["theme"]["basePaletteColor"]] + list(spec["theme"]["appHeader"].values())
    assert {c.upper() for c in colours} <= allowed


def test_status_choice_colours_pass_aa_with_their_text(brand):
    for label, pair in brand["status"].items():
        assert contrast(pair["bg"], pair["fg"]) >= 4.5, label


def test_status_chips_are_readable_with_the_grid_controls_own_text_colour(brand):
    """The Power Apps grid control draws OptionSet colour chips with its own dark text and ignores the brand fg
    (tenant, 23 Nov 2026: 'Ordered' #0D0E1C was unreadable). Every background must also pass 4.5:1 with that text."""
    grid_text = brand["gridChipText"]
    for label, pair in brand["status"].items():
        assert contrast(pair["bg"], grid_text) >= 4.5, label
