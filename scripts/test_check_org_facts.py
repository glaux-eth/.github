import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_org_facts import ROOT, check, check_security


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.facts = json.loads((ROOT / "org-facts.json").read_text(encoding="utf-8"))
        self.readme = (ROOT / "profile/README.md").read_text(encoding="utf-8")
        self.security = (ROOT / "SECURITY.md").read_text(encoding="utf-8")

    def assert_rejected(self, before, after):
        changed = self.readme.replace(before, after, 1)
        self.assertNotEqual(changed, self.readme, before)
        self.assertTrue(list(check(changed, self.facts)), before)

    def test_profile_matches(self):
        self.assertEqual(list(check(self.readme, self.facts)), [])

    def test_old_claims_even_if_current_figures_remain(self):
        for claim in (
            "v0.5.0", "v0.5.1", "5,490,276 gas", "**6 signers**",
            "passed across all four Sepolia networks",
            "ERC-4337 estimation passed on **all 4**\nSepolia networks",
            "`v1.2.0` adds `QuorumFp4WindowEval`",
            "`v1.2.0` introduced `QuorumFp4WindowEval`",
            "capability fragments for delegated `SLH-DSA` spending",
            (
                "- **[Capability fragments](https://github.com/glaux-eth/glaux/blob/v0.14.0/"
                "src/modules/GlauxCapabilityFragmentAccount.sol) (experimental).** "
                "The opt-in `GlauxCapabilityFragmentAccount` module defines delegated "
                "`SLH-DSA` spending classes."
            ),
        ):
            with self.subTest(claim=claim):
                augmented = claim + "\n" + self.readme
                self.assertTrue(list(check(augmented, self.facts)))

    def test_each_tagged_github_url(self):
        urls = re.findall(r"https://github\.com/glaux-eth/[^)]+/v\d+\.\d+\.\d+[^)]*", self.readme)
        self.assertTrue(urls)
        for url in urls:
            with self.subTest(url=url):
                self.assert_rejected(url, re.sub(r"/v\d+\.\d+\.\d+", "/v9.9.9", url))

    def test_release_labels_and_pins(self):
        for version in self.facts["releases"].values():
            with self.subTest(version=version):
                self.assert_rejected(f"[`{version}`]", "[`v9.9.9`]")
        releases = self.facts["releases"]
        core = self.facts["historical_versions"]["prover_core"]
        self.assert_rejected(f"/tree/{releases['glaux']}/sdk", "/tree/main/sdk")
        self.assert_rejected(f"/blob/{releases['pq-stark-prover']}/quorum", f"/blob/{core}/quorum")

    def test_package_versions_and_tags(self):
        for name, package in self.facts["npm"].items():
            with self.subTest(name=name):
                self.assert_rejected(f"{name}@{package['version']}", f"{name}@9.9.9")
                self.assert_rejected(f"{name}/v/{package['version']}", f"{name}/v/9.9.9")
                self.assert_rejected(f"({package['tag']})", "(next)")

    def test_each_address_required(self):
        for role, address in self.facts["addresses"].items():
            with self.subTest(role=role):
                self.assert_rejected(address, "0x" + "0" * 40)

    def test_address_swap(self):
        addresses = self.facts["addresses"]
        first, second = addresses["F"], addresses["Entry"]
        swapped = self.readme.replace(first, "TEMP").replace(second, first).replace("TEMP", second)
        self.assertTrue(list(check(swapped, self.facts)))

    def test_metrics_and_break_even(self):
        metrics = self.facts["metrics"]
        quorum = metrics["blinded_quorum"]
        for value in (
            f"{metrics['mainnet_gas_per_signature']:,}",
            f"{metrics['verifier_runtime_bytes']:,}",
            f"{metrics['leansphincs_runtime_bytes']:,}",
            f"t* = {quorum['gas_break_even_signers']}",
            f"{quorum['gas_break_even_signers']} signers",
            f"{quorum['calldata_break_even_signers']} signers",
            *(f"{v:,}" for key, v in quorum.items() if not key.endswith("_signers")),
        ):
            with self.subTest(value=value):
                self.assert_rejected(value, "9" + value)

    def test_metric_repetitions_match_facts(self):
        metrics = self.facts["metrics"]
        repeats = (
            f"{metrics['mainnet_gas_per_signature']:,} gas/sig",
            f"{metrics['leansphincs_runtime_bytes']:,} B runtime",
            f"{metrics['verifier_runtime_bytes']:,} B runtime",
        )
        self.assertEqual(list(check("\n".join((*repeats, self.readme)), self.facts)), [])
        for claim in repeats:
            with self.subTest(claim=claim):
                extra_wrong_value = f"9{claim}\n{self.readme}"
                self.assertTrue(list(check(extra_wrong_value, self.facts)))
                only_one_value = self.readme.replace(claim, "metric", self.readme.count(claim) - 1)
                self.assertTrue(list(check(only_one_value, self.facts)))

    def test_estimates_and_verification_have_different_coverage(self):
        for value in ("500,000", "Base Sepolia and OP", "AA13", "714,172", "passed on all four"):
            with self.subTest(value=value):
                self.assert_rejected(value, "unknown")

    def test_facts_are_authoritative(self):
        self.facts["metrics"]["blinded_quorum"]["worst_case_gas"] += 1
        self.assertTrue(list(check(self.readme, self.facts)))

    def test_consistent_prover_release_update(self):
        releases = self.facts["releases"]
        old = releases["pq-stark-prover"]
        updated = re.sub(
            rf"(pq-stark-prover/(?:releases/tag|blob|tree)/){re.escape(old)}\b",
            r"\1v9.9.9",
            self.readme,
        )
        updated = updated.replace(f"`{old}`", "`v9.9.9`")
        releases["pq-stark-prover"] = "v9.9.9"
        self.assertEqual(list(check(updated, self.facts)), [])

    def test_warning_required(self):
        self.assert_rejected("Unaudited", "Audited")

    def test_anonymity_boundary_required(self):
        self.assert_rejected("unanimity or dominant weights", "some thresholds")

    def test_leansphincs_fips_boundary_required(self):
        self.assert_rejected("; not FIPS 205)", ")")

    def test_unpublished_sdk_note(self):
        self.assert_rejected("is prepared in the repository but not yet published", "is published")
        repo_sdk = self.facts["releases"]["glaux"].removeprefix("v")
        old_sdk = self.facts["npm"]["@glaux-eth/sdk"]["version"]
        self.facts["npm"]["@glaux-eth/sdk"]["version"] = repo_sdk
        updated = self.readme.replace(
            f"@glaux-eth/sdk@{old_sdk}", f"@glaux-eth/sdk@{repo_sdk}"
        ).replace(
            f"@glaux-eth/sdk/v/{old_sdk}", f"@glaux-eth/sdk/v/{repo_sdk}"
        )
        self.assertEqual(
            list(check(updated, self.facts)),
            ["Remove the unpublished SDK note: npm matches the glaux release"],
        )
        note = (
            f"\n`@glaux-eth/sdk@{repo_sdk}` is prepared in the repository "
            "but not yet published on npm.\n"
        )
        self.assertIn(note, updated)
        self.assertEqual(list(check(updated.replace(note, ""), self.facts)), [])

    def test_unlisted_repositories_rejected(self):
        for repo in ("pq-compact-module", "glaux-rd-private"):
            with self.subTest(repo=repo):
                row = f"| [`{repo}`](https://github.com/glaux-eth/{repo}) | — | x | y |\n"
                anchor = "| [`fips205-evm-bench`]"
                self.assert_rejected(anchor, row + anchor)
        self.assert_rejected("## Contact", "Archived: pq-compact-module\n\n## Contact")

    def test_unexpected_attribution_in_body_rejected(self):
        for line in (
            "AI tools assisted with implementation and review.",
            "Documentation drafted with AI assistance.",
            "AI-generated summary.",
            "Built with AI.",
            "Tools assisted with implementation and review.",
            "Generated by an external tool.",
            "Co-authored with a contributor.",
            "Drafted with automated assistance.",
        ):
            with self.subTest(line=line):
                self.assertEqual(
                    list(check(f"{line}\n\n{self.readme}", self.facts)),
                    [f"Unexpected attribution on the organization profile: {line}"],
                )

    def test_footer_requires_only_the_maintainer_credit(self):
        for before, after in (
            ("---\n\nCreated", "---\n\nTools assisted with implementation and review.\n\nCreated"),
            ("---\n\nCreated", "---\n\nDrafted with automated assistance.\n\nCreated"),
            ("---\n\nCreated", "---\n\nExtra line.\n\n---\n\nCreated"),
            ("\n---\n", "\n"),
            ("[@bernalli](https://github.com/bernalli)", "[@other](https://github.com/other)"),
            ("Created and maintained by ", "Maintained by "),
            (
                "([@bernalli](https://github.com/bernalli)).",
                "([@bernalli](https://github.com/bernalli)) and a contributor.",
            ),
        ):
            with self.subTest(replacement=after):
                changed = self.readme.replace(before, after, 1)
                self.assertNotEqual(changed, self.readme)
                self.assertIn(
                    "Expected only the maintainer credit after the footer separator",
                    list(check(changed, self.facts)),
                )
        missing_name = re.sub(
            r"Created and maintained by [^\n]+ \(\[@bernalli\]",
            "Created and maintained by  ([@bernalli]",
            self.readme,
            count=1,
        )
        self.assertNotEqual(missing_name, self.readme)
        self.assertEqual(
            list(check(missing_name, self.facts)),
            ["Expected only the maintainer credit after the footer separator"],
        )
        self.assertEqual(
            list(check(self.readme + "\nExtra line.\n", self.facts)),
            ["Expected only the maintainer credit after the footer separator"],
        )

    def test_security_policy_matches(self):
        self.assertEqual(list(check_security(self.security, self.facts)), [])
        for old in ("v0.5.0", "v0.5.1", "v0.8.0"):
            with self.subTest(old=old):
                stale = self.security.replace(self.facts["releases"]["pq-stark-prover"], old)
                self.assertTrue(list(check_security(stale, self.facts)))
        missing_slh = self.security.replace(self.facts["releases"]["slh-dsa-verifier"], "v9.9.9")
        self.assertTrue(list(check_security(missing_slh, self.facts)))
        for bad_verb in ("added", "introduced"):
            with self.subTest(bad_verb=bad_verb):
                bad_window_eval = self.security.replace(
                    "`v1.2.0` rewrote `QuorumFp4WindowEval`",
                    f"`v1.2.0` {bad_verb} `QuorumFp4WindowEval`",
                )
                self.assertNotEqual(bad_window_eval, self.security)
                self.assertTrue(list(check_security(bad_window_eval, self.facts)))


if __name__ == "__main__":
    unittest.main()
