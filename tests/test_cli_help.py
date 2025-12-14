# tests/test_cli_help.py
"""
Tests for Issue #44: Add config file info to unfollow --help

Verifies that the help output includes:
- Config file location
- Available config options
"""

import subprocess
import sys
import unittest


class TestCliHelpOutput(unittest.TestCase):
    """Test that help output includes config file information."""

    @classmethod
    def setUpClass(cls):
        """Get the help output once for all tests."""
        result = subprocess.run(
            [sys.executable, "-m", "unfollow.cli", "--help"],
            capture_output=True,
            text=True
        )
        cls.help_output = result.stdout

    def test_help_contains_config_file_location(self):
        """Help output should show the config file location."""
        self.assertIn("Config file location:", self.help_output)
        self.assertIn("unfollow.toml", self.help_output)

    def test_help_contains_configuration_section(self):
        """Help output should have a Configuration section."""
        self.assertIn("Configuration:", self.help_output)

    def test_help_contains_appearance_options(self):
        """Help output should list appearance config options."""
        self.assertIn("[appearance.styling]", self.help_output)
        self.assertIn("theme", self.help_output)
        self.assertIn("[appearance.emojis]", self.help_output)

    def test_help_contains_locale_options(self):
        """Help output should list locale config options."""
        self.assertIn("[locale]", self.help_output)
        self.assertIn("locale", self.help_output)

    def test_help_mentions_available_themes(self):
        """Help output should mention available themes."""
        # Check that all themes are mentioned
        self.assertIn("regular", self.help_output)
        self.assertIn("panels", self.help_output)
        self.assertIn("bubbles", self.help_output)
        self.assertIn("simple", self.help_output)


if __name__ == "__main__":
    unittest.main()
