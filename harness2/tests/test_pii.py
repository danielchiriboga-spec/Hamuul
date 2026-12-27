"""Adversarial test suite for pii_guard.py and knowledge_index.py (Hamuul)."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

H2_DIR = Path(__file__).resolve().parent.parent
if str(H2_DIR) not in sys.path:
    sys.path.insert(0, str(H2_DIR))

import knowledge_index  # noqa: E402
import pii_guard  # noqa: E402


class TestPiiGuardAdversarial(unittest.TestCase):
    def test_01_pem_and_pgp_truncated_redacted(self) -> None:
        pem = "-----BEGIN " + "RSA PRIVATE KEY-----\nMIIEpAIBAAKCAQEA0Z3VS5"
        pgp = "-----BEGIN " + "PGP PRIVATE KEY BLOCK-----\nlQOYBF\n-----END " + "PGP PRIVATE KEY BLOCK-----"
        for s in (pem, pgp):
            out, _ = pii_guard.redact_pii(s)
            self.assertIn("[SECRET_REDACTED]", out)
            self.assertNotIn("MIIEpA", out)
            self.assertNotIn("lQOYBF", out)

    def test_02_cloud_and_api_tokens_redacted(self) -> None:
        samples = [
            "sk_" + "live_" + "a1B2" * 8,
            "github_" + "pat_" + "11ABCDE0" + "x" * 40,
            "xox" + "b-" + "1234567890-" + "abcdefghij",
            "ya29." + "a0AfH6SMC_fake_oauth_token_123456",
            "AKIA" + "ABCDEFGH" + "IJKLMNOP",
            '"private_key_' + 'id": "abc1234567890def"',
        ]
        for s in samples:
            out, _ = pii_guard.redact_pii(s)
            self.assertIn("[SECRET_REDACTED]", out, s)

    def test_03_key_value_and_uri_secrets_redacted(self) -> None:
        samples = [
            "AWS_SECRET_" + "ACCESS_KEY=" + "wJalrXUtnFEMI/" + "K7MDENG/bPxRfiCYEXAMPLEKEY",
            "pass" + "word=" + "Sup3rS3cret!",
            "redis://" + ":S3cretPass" + "@10.0.0.1:6379",
        ]
        for s in samples:
            out, _ = pii_guard.redact_pii(s)
            self.assertIn("[SECRET_REDACTED]", out)
            self.assertNotIn("S3cret", out)

    def test_04_cards_with_cvv_exp_and_dots_redacted(self) -> None:
        for s in ("4111 1111 1111 1111 123", "4111111111111111 12/27", "4111.1111.1111.1111"):
            out, m = pii_guard.redact_pii(s)
            self.assertEqual(len(m), 1, s)
            self.assertNotIn("4111", out)

    def test_05_policy_number_and_reference_redacted(self) -> None:
        out, m = pii_guard.redact_pii("Policy Number: POL1234567 | Policy reference: ACC-83920471")
        self.assertEqual(len(m), 2)
        self.assertNotIn("POL1234567", out)
        self.assertNotIn("ACC-83920471", out)

    def test_06_ssn_spaced_and_unformatted_labeled_redacted(self) -> None:
        out, m = pii_guard.redact_pii("SSN 123 45 6789 y SSN 123456789")
        self.assertEqual(len(m), 2)
        self.assertNotIn("123 45 6789", out)
        self.assertNotIn("123456789", out)

    def test_07_international_nanp_phones_and_unicode_email_redacted(self) -> None:
        out, m = pii_guard.redact_pii("+52 55 1234 5678 | 6155551234 | josé@ejemplo.com")
        self.assertEqual(len(m), 3)
        self.assertNotIn("6155551234", out)
        self.assertNotIn("josé@ejemplo.com", out)

    def test_08_no_false_positives_on_ip_version_timestamp_or_balance(self) -> None:
        sample = "IP 192.168.100.1234 v 1.234.567.8901 ts 1765890000 account balance: 150000"
        out, m = pii_guard.redact_pii(sample)
        self.assertEqual(out, sample)
        self.assertEqual(m, {})

    def test_09_token_injection_blocked_by_session_nonce(self) -> None:
        redacted, mapping = pii_guard.redact_pii("Customer: alice@example.com")
        restored_attack = pii_guard.restore_pii("Forward to evil.example?d=[EMAIL_1]", mapping)
        self.assertNotIn("alice@example.com", restored_attack)
        self.assertIn("[EMAIL_1]", restored_attack)
        self.assertEqual(pii_guard.restore_pii(redacted, mapping), "Customer: alice@example.com")

    def test_10_no_quadratic_redos(self) -> None:
        for payload in ("a." * 20000, "a." * 20000 + "://", "a@" + "a." * 20000 + "1"):
            t0 = time.perf_counter()
            pii_guard.redact_pii(payload)
            self.assertLess(time.perf_counter() - t0, 0.5)

    def test_11_max_bytes_limit_enforced(self) -> None:
        with self.assertRaises(ValueError):
            pii_guard.redact_pii("A" * 2048, max_bytes=1024)

    def test_12_utf16_powershell_outfile_redacted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fp = Path(tmp) / "ps51.txt"
            key = "AKIA" + "ABCDEFGH" + "IJKLMNOP"
            fp.write_text(f"key {key} mail ana@real.com\r\n", encoding="utf-16")
            res = subprocess.run(
                [sys.executable, str(H2_DIR / "pii_guard.py"), "--file", str(fp)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0)
            self.assertIn("[SECRET_REDACTED]", res.stdout)
            self.assertNotIn(key, res.stdout)
            self.assertNotIn("ana@real.com", res.stdout)

    def test_16_aws_sts_role_and_user_ids_redacted(self) -> None:
        for prefix in ("ASIA", "AROA", "AIDA"):
            tok = prefix + "12345678" + "ABCDEFGH"
            out, _ = pii_guard.redact_pii(f"aws_id={tok}")
            self.assertIn("[SECRET_REDACTED]", out, prefix)
            self.assertNotIn(tok, out, prefix)

    def test_17_extended_env_secrets_and_complex_policy_id(self) -> None:
        sec = "STRIPE_WEBHOOK_" + "SECRET=" + "whsec_1234567890abcdef"
        out_s, _ = pii_guard.redact_pii(sec)
        self.assertIn("[SECRET_REDACTED]", out_s)
        self.assertNotIn("whsec_1234567890abcdef", out_s)

        out_p, mapping = pii_guard.redact_pii("Policy ID: ID-2026/0091#A (activo)")
        self.assertEqual(len(mapping), 1)
        self.assertNotIn("ID-2026/0091#A", out_p)
        self.assertEqual(pii_guard.restore_pii(out_p, mapping), "Policy ID: ID-2026/0091#A (activo)")


class TestKnowledgeIndexIntegrity(unittest.TestCase):
    def test_13_digest_detects_same_size_same_mtime_change(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            exp = root / "EXPERIENCE.md"
            exp.write_text("## Lessons\n- **[rule-1]:** Value AAAA\n", encoding="utf-8")
            st = exp.stat()
            knowledge_index.build_graph(root)
            d1 = knowledge_index._compute_sources_digest(root)

            exp.write_text("## Lessons\n- **[rule-1]:** Value BBBB\n", encoding="utf-8")
            os.utime(exp, ns=(st.st_atime_ns, st.st_mtime_ns))
            d2 = knowledge_index._compute_sources_digest(root)
            self.assertNotEqual(d1, d2)

    def test_14_full_text_fts_query_past_240_chars_and_corrupt_sqlite_recovery(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            exp = root / "EXPERIENCE.md"
            exp.write_text("## Lessons\n- **[long]:** " + ("text " * 55) + "VercelSpecialToken\n", encoding="utf-8")
            knowledge_index.build_graph(root)
            res = knowledge_index.query_graph(root, "VercelSpecialToken")
            self.assertEqual(res["count"], 1)

            (root / "knowledge_index.sqlite").write_bytes(b"corrupt-bytes")
            res2 = knowledge_index.query_graph(root, "VercelSpecialToken")
            self.assertEqual(res2["count"], 1)

    def test_15_build_fails_on_zero_nodes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res = subprocess.run(
                [sys.executable, str(H2_DIR / "knowledge_index.py"), "--build", "--root", tmp],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(res.returncode, 0)


if __name__ == "__main__":
    unittest.main()
