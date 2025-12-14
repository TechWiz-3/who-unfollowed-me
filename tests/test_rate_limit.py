# tests/test_rate_limit.py
"""
Tests for Issue #29: Explicitly return Error when GitHub API rate limit is exceeded

Verifies that:
- RateLimitError exception exists
- check_rate_limit function properly detects rate limit errors
- A helpful error message is displayed when rate limit is hit
"""

import unittest
from unittest.mock import Mock, patch
import io


class TestRateLimitError(unittest.TestCase):
    """Test RateLimitError exception class."""

    def test_rate_limit_error_exists(self):
        """RateLimitError exception should be importable."""
        from unfollow.unfollow import RateLimitError
        self.assertTrue(issubclass(RateLimitError, Exception))

    def test_rate_limit_error_message(self):
        """RateLimitError should store the error message."""
        from unfollow.unfollow import RateLimitError
        error = RateLimitError("Test rate limit message")
        self.assertEqual(str(error), "Test rate limit message")


class TestCheckRateLimit(unittest.TestCase):
    """Test check_rate_limit function."""

    def test_check_rate_limit_passes_on_200(self):
        """check_rate_limit should not raise on successful responses."""
        from unfollow.unfollow import check_rate_limit

        mock_response = Mock()
        mock_response.status_code = 200

        # Should not raise
        check_rate_limit(mock_response)

    def test_check_rate_limit_passes_on_404(self):
        """check_rate_limit should not raise on 404 responses."""
        from unfollow.unfollow import check_rate_limit

        mock_response = Mock()
        mock_response.status_code = 404

        # Should not raise
        check_rate_limit(mock_response)

    @patch('unfollow.unfollow.Console')
    def test_check_rate_limit_raises_on_rate_limit(self, mock_console):
        """check_rate_limit should raise RateLimitError on rate limit."""
        from unfollow.unfollow import check_rate_limit, RateLimitError

        mock_response = Mock()
        mock_response.status_code = 403
        mock_response.json.return_value = {
            "message": "API rate limit exceeded for 1.2.3.4."
        }

        with self.assertRaises(RateLimitError):
            check_rate_limit(mock_response)

    @patch('unfollow.unfollow.Console')
    def test_check_rate_limit_prints_helpful_message(self, mock_console):
        """check_rate_limit should print helpful message on rate limit."""
        from unfollow.unfollow import check_rate_limit, RateLimitError

        mock_response = Mock()
        mock_response.status_code = 403
        mock_response.json.return_value = {
            "message": "API rate limit exceeded for 1.2.3.4."
        }

        mock_console_instance = Mock()
        mock_console.return_value = mock_console_instance

        try:
            check_rate_limit(mock_response)
        except RateLimitError:
            pass

        # Verify helpful message was printed
        mock_console_instance.print.assert_called_once()
        call_args = str(mock_console_instance.print.call_args)
        self.assertIn("rate limit", call_args.lower())
        self.assertIn("token", call_args.lower())

    def test_check_rate_limit_ignores_non_rate_limit_403(self):
        """check_rate_limit should not raise on non-rate-limit 403 errors."""
        from unfollow.unfollow import check_rate_limit, RateLimitError

        mock_response = Mock()
        mock_response.status_code = 403
        mock_response.json.return_value = {
            "message": "Resource not accessible by integration"
        }

        # Should not raise RateLimitError for non-rate-limit 403
        check_rate_limit(mock_response)

    def test_check_rate_limit_handles_invalid_json(self):
        """check_rate_limit should handle invalid JSON gracefully."""
        from unfollow.unfollow import check_rate_limit

        mock_response = Mock()
        mock_response.status_code = 403
        mock_response.json.side_effect = ValueError("No JSON")

        # Should not raise
        check_rate_limit(mock_response)


class TestAPIFunctionsRateLimitIntegration(unittest.TestCase):
    """Test that API functions properly handle rate limits."""

    @patch('unfollow.unfollow.requests.get')
    @patch('unfollow.unfollow.Console')
    def test_get_followers_raises_on_rate_limit(self, mock_console, mock_get):
        """get_followers should raise RateLimitError on rate limit."""
        from unfollow.unfollow import get_followers, RateLimitError

        mock_response = Mock()
        mock_response.status_code = 403
        mock_response.json.return_value = {
            "message": "API rate limit exceeded"
        }
        mock_get.return_value = mock_response

        with self.assertRaises(RateLimitError):
            get_followers("testuser")

    @patch('unfollow.unfollow.requests.get')
    @patch('unfollow.unfollow.Console')
    def test_get_follow_num_raises_on_rate_limit(self, mock_console, mock_get):
        """get_follow_num should raise RateLimitError on rate limit."""
        from unfollow.unfollow import get_follow_num, RateLimitError

        mock_response = Mock()
        mock_response.status_code = 403
        mock_response.json.return_value = {
            "message": "API rate limit exceeded"
        }
        mock_get.return_value = mock_response

        with self.assertRaises(RateLimitError):
            get_follow_num("testuser")

    @patch('unfollow.unfollow.requests.get')
    @patch('unfollow.unfollow.Console')
    def test_check_deleted_raises_on_rate_limit(self, mock_console, mock_get):
        """check_deleted should raise RateLimitError on rate limit."""
        from unfollow.unfollow import check_deleted, RateLimitError

        mock_response = Mock()
        mock_response.status_code = 403
        mock_response.json.return_value = {
            "message": "API rate limit exceeded"
        }
        mock_get.return_value = mock_response

        with self.assertRaises(RateLimitError):
            check_deleted("testuser")


if __name__ == "__main__":
    unittest.main()
