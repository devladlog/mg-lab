"""Every colour pair the app shows passes WCAG 2.1 AA for normal text (4.5:1), and the theme YAML follows the brand."""
import pytest
import yaml

from conftest import SRC


def luminance(hex_colour):
    h = hex_colour.lstrip("#")
    channels = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def test_the_contrast_formula_matches_known_values():
    assert contrast("#000000", "#FFFFFF") == pytest.approx(21.0)
    assert contrast("#777777", "#FFFFFF") == pytest.approx(4.48, abs=0.01)   # the classic just-failing grey


def test_every_status_chip_passes_aa(brand):
    for label, pair in brand["status"].items():
        assert contrast(pair["bg"], pair["fg"]) >= 4.5, label


def test_every_extra_pair_passes_aa(extras):
    for name, pair in extras["pairs"].items():
        assert contrast(pair["bg"], pair["fg"]) >= 4.5, name


def test_white_on_the_brand_blue_would_fail_which_is_why_submitted_uses_navy(brand):
    assert contrast(brand["colors"]["mgBlue"], brand["colors"]["white"]) < 4.5
    assert brand["status"]["Submitted"]["fg"] == brand["colors"]["spaceNavy"]


def test_the_theme_yaml_uses_the_brand_seed_and_navy(brand):
    theme = yaml.safe_load((SRC / "brand" / "mg-lab.theme.yaml").read_text(encoding="utf-8"))["Themes"]["MG Lab"]
    assert theme["BasePaletteColor"] == brand["canvasTheme"]["seed"]
    assert theme["ColorOverrides"]["Darker40"] == brand["colors"]["spaceNavy"]
    assert theme["Font"].startswith(f"'{brand['canvasTheme']['font']}'")
