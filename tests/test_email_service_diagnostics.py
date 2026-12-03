"""Secret-safe tests for temporary SMTP failure diagnostics.

All SMTP operations are mocked; these tests never connect to an SMTP server.
"""

import importlib.util
import logging
import sys
import types
import unittest
from enum import Enum
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch


class _UserRole(Enum):
    ADMIN = "ADMIN"
    MEMBER = "MEMBER"


def _load_email_service_with_stubs():
    config_module = types.ModuleType("app.config")
    config_module.settings = SimpleNamespace(
        SMTP_HOST="smtp-host-sensitive-sentinel",
        SMTP_PORT=587,
        SMTP_USER="smtp-user-sensitive-sentinel",
        SMTP_PASSWORD="smtp-password-sensitive-sentinel",
        SMTP_FROM="sender-sensitive-sentinel",
        FRONTEND_URL="https://reset-link-sensitive-sentinel.invalid",
        PASSWORD_RESET_EXPIRE_MINUTES=30,
        INVITATION_EXPIRE_HOURS=48,
    )
    models_module = types.ModuleType("app.models")
    models_module.UserRole = _UserRole
    smtp_module = types.ModuleType("aiosmtplib")
    smtp_module.SMTP = Mock

    module_path = (
        Path(__file__).resolve().parents[1]
        / "app"
        / "services"
        / "email_service.py"
    )
    spec = importlib.util.spec_from_file_location(
        "fraudguard_email_service_under_test", module_path
    )
    module = importlib.util.module_from_spec(spec)
    with patch.dict(
        sys.modules,
        {
            "app.config": config_module,
            "app.models": models_module,
            "aiosmtplib": smtp_module,
        },
    ):
        spec.loader.exec_module(module)
    return module


email_service = _load_email_service_with_stubs()


def _smtp_client():
    return SimpleNamespace(
        connect=AsyncMock(),
        starttls=AsyncMock(),
        login=AsyncMock(),
        send_message=AsyncMock(),
        quit=AsyncMock(),
        close=Mock(),
    )


class PasswordResetSmtpDiagnosticTests(unittest.IsolatedAsyncioTestCase):
    async def test_failure_logs_stage_type_and_numeric_code_only(self):
        failures = (
            ("SMTP connection", "connect"),
            ("TLS/STARTTLS negotiation", "starttls"),
            ("authentication", "login"),
            ("message submission", "send_message"),
        )

        for stage, operation in failures:
            with self.subTest(stage=stage):
                client = _smtp_client()
                error = RuntimeError(
                    "exception-text-sensitive-sentinel"
                )
                error.code = 535
                getattr(client, operation).side_effect = error

                with (
                    patch.object(email_service.aiosmtplib, "SMTP", return_value=client),
                    self.assertLogs(email_service.logger.name, level=logging.WARNING) as captured,
                ):
                    sent = await email_service.send_password_reset_email(
                        "recipient-sensitive-sentinel@example.invalid",
                        "reset-token-sensitive-sentinel",
                    )

                self.assertFalse(sent)
                log_text = "\n".join(captured.output)
                self.assertIn(f"stage={stage}", log_text)
                self.assertIn("exception=RuntimeError", log_text)
                self.assertIn("response_code=535", log_text)
                for sensitive_marker in (
                    "exception-text-sensitive-sentinel",
                    "smtp-host-sensitive-sentinel",
                    "smtp-user-sensitive-sentinel",
                    "smtp-password-sensitive-sentinel",
                    "sender-sensitive-sentinel",
                    "recipient-sensitive-sentinel",
                    "reset-link-sensitive-sentinel",
                    "reset-token-sensitive-sentinel",
                ):
                    self.assertNotIn(sensitive_marker, log_text)
                client.close.assert_called_once_with()

    async def test_missing_response_code_is_reported_as_unavailable(self):
        client = _smtp_client()
        client.connect.side_effect = RuntimeError(
            "exception-text-sensitive-sentinel"
        )

        with (
            patch.object(email_service.aiosmtplib, "SMTP", return_value=client),
            self.assertLogs(email_service.logger.name, level=logging.WARNING) as captured,
        ):
            sent = await email_service.send_password_reset_email(
                "recipient-sensitive-sentinel@example.invalid",
                "reset-token-sensitive-sentinel",
            )

        self.assertFalse(sent)
        log_text = "\n".join(captured.output)
        self.assertIn("response_code=unavailable", log_text)
        self.assertNotIn("exception-text-sensitive-sentinel", log_text)

    async def test_success_uses_expected_tls_auth_and_submission_stages(self):
        client = _smtp_client()
        with patch.object(email_service.aiosmtplib, "SMTP", return_value=client) as smtp:
            sent = await email_service.send_password_reset_email(
                "recipient-sensitive-sentinel@example.invalid",
                "reset-token-sensitive-sentinel",
            )

        self.assertTrue(sent)
        self.assertEqual(smtp.call_args.kwargs["use_tls"], False)
        self.assertEqual(smtp.call_args.kwargs["start_tls"], False)
        client.connect.assert_awaited_once()
        client.starttls.assert_awaited_once()
        client.login.assert_awaited_once_with(
            email_service.settings.SMTP_USER,
            email_service.settings.SMTP_PASSWORD,
        )
        client.send_message.assert_awaited_once()
        client.quit.assert_awaited_once()
        client.close.assert_called_once_with()

    async def test_implicit_tls_connect_failure_is_labeled(self):
        email_service.settings.SMTP_PORT = 465
        client = _smtp_client()
        client.connect.side_effect = RuntimeError("sensitive exception text")

        try:
            with (
                patch.object(email_service.aiosmtplib, "SMTP", return_value=client) as smtp,
                self.assertLogs(email_service.logger.name, level=logging.WARNING) as captured,
            ):
                sent = await email_service.send_password_reset_email(
                    "recipient-sensitive-sentinel@example.invalid",
                    "reset-token-sensitive-sentinel",
                )
        finally:
            email_service.settings.SMTP_PORT = 587

        self.assertFalse(sent)
        self.assertEqual(smtp.call_args.kwargs["use_tls"], True)
        self.assertIn(
            "stage=SMTP connection (implicit TLS)",
            "\n".join(captured.output),
        )
        self.assertNotIn("sensitive exception text", "\n".join(captured.output))


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING)
    unittest.main()
