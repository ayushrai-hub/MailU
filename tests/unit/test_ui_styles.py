"""
Test Module: UI Styles

Tests against: Day 10 Phase 1 - Visual Design Requirements
Coverage Target: 100%
"""

import pytest
from unittest.mock import patch, Mock
import streamlit as st

from src.ui.styles import (
    COLORS,
    TYPOGRAPHY,
    SPACING,
    BORDER_RADIUS,
    SHADOWS,
    TRANSITIONS,
    BREAKPOINTS,
    get_base_css,
    apply_custom_css,
    get_color,
    get_theme_config
)


class TestStyleConstants:
    """Test style constants"""
    
    def test_colors_exist(self):
        """Test that color constants are defined"""
        assert isinstance(COLORS, dict)
        assert len(COLORS) > 0
        assert "primary" in COLORS
        assert "secondary" in COLORS
        assert "background" in COLORS
        assert "text_primary" in COLORS
    
    def test_colors_are_valid_hex(self):
        """Test that colors are valid hex values"""
        for color_name, color_value in COLORS.items():
            assert isinstance(color_value, str)
            assert color_value.startswith("#")
            assert len(color_value) == 7  # #RRGGBB format
    
    def test_typography_constants(self):
        """Test typography constants"""
        assert isinstance(TYPOGRAPHY, dict)
        assert "font_family" in TYPOGRAPHY
        assert "font_size_base" in TYPOGRAPHY
        assert "font_weight_normal" in TYPOGRAPHY
    
    def test_spacing_constants(self):
        """Test spacing constants"""
        assert isinstance(SPACING, dict)
        assert all(isinstance(v, str) for v in SPACING.values())
        assert all("rem" in v for v in SPACING.values())
    
    def test_border_radius_constants(self):
        """Test border radius constants"""
        assert isinstance(BORDER_RADIUS, dict)
        assert all(isinstance(v, str) for v in BORDER_RADIUS.values())
    
    def test_shadows_constants(self):
        """Test shadow constants"""
        assert isinstance(SHADOWS, dict)
        assert "none" in SHADOWS
    
    def test_transitions_constants(self):
        """Test transition constants"""
        assert isinstance(TRANSITIONS, dict)
        assert all(isinstance(v, str) for v in TRANSITIONS.values())
    
    def test_breakpoints_constants(self):
        """Test breakpoint constants"""
        assert isinstance(BREAKPOINTS, dict)
        assert "mobile" in BREAKPOINTS
        assert "tablet" in BREAKPOINTS
        assert "desktop" in BREAKPOINTS


class TestCSSFunctions:
    """Test CSS generation functions"""
    
    def test_get_base_css_returns_string(self):
        """Test that get_base_css returns a string"""
        css = get_base_css()
        assert isinstance(css, str)
        assert len(css) > 0
    
    def test_get_base_css_contains_style_tag(self):
        """Test that CSS contains style tag"""
        css = get_base_css()
        assert "<style>" in css
        assert "</style>" in css
    
    def test_get_base_css_contains_colors(self):
        """Test that CSS contains color variables"""
        css = get_base_css()
        assert "--color-primary" in css
        assert "--color-secondary" in css
    
    def test_get_base_css_contains_responsive(self):
        """Test that CSS contains responsive design"""
        css = get_base_css()
        assert "@media" in css
        assert "mobile" in css.lower() or "max-width" in css
    
    def test_get_base_css_contains_animations(self):
        """Test that CSS contains animations"""
        css = get_base_css()
        assert "@keyframes" in css or "animation" in css
    
    @patch('src.ui.styles.st')
    def test_apply_custom_css_calls_markdown(self, mock_st):
        """Test that apply_custom_css calls st.markdown"""
        apply_custom_css()
        mock_st.markdown.assert_called_once()
    
    @patch('src.ui.styles.st')
    def test_apply_custom_css_uses_unsafe_html(self, mock_st):
        """Test that apply_custom_css uses unsafe_allow_html"""
        apply_custom_css()
        call_kwargs = mock_st.markdown.call_args[1]
        assert call_kwargs.get("unsafe_allow_html") is True


class TestColorFunctions:
    """Test color utility functions"""
    
    def test_get_color_returns_color_value(self):
        """Test that get_color returns the correct color value"""
        color = get_color("primary")
        assert color == COLORS["primary"]
        assert isinstance(color, str)
        assert color.startswith("#")
    
    def test_get_color_raises_key_error_for_invalid_color(self):
        """Test that get_color raises KeyError for invalid color"""
        with pytest.raises(KeyError):
            get_color("nonexistent_color")
    
    def test_get_color_all_colors(self):
        """Test that get_color works for all defined colors"""
        for color_name in COLORS.keys():
            color_value = get_color(color_name)
            assert color_value == COLORS[color_name]


class TestThemeConfig:
    """Test theme configuration"""
    
    def test_get_theme_config_returns_dict(self):
        """Test that get_theme_config returns a dictionary"""
        config = get_theme_config()
        assert isinstance(config, dict)
    
    def test_get_theme_config_contains_required_keys(self):
        """Test that theme config contains required keys"""
        config = get_theme_config()
        assert "primaryColor" in config
        assert "backgroundColor" in config
        assert "textColor" in config
        assert "font" in config
    
    def test_get_theme_config_values_are_valid(self):
        """Test that theme config values are valid"""
        config = get_theme_config()
        assert config["primaryColor"] in COLORS.values()
        assert config["backgroundColor"] in COLORS.values()
        assert isinstance(config["font"], str)
        assert len(config["font"]) > 0
