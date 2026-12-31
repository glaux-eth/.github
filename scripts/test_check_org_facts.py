import json
import re
import unittest

from scripts.check_org_facts import ROOT, check, check_security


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
                "- **[Capability fragments](https://github.com/glaux-eth/glaux/blob/v0.15.0/"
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

    def test_glaux_release_scope(self):
        manifest_base = "https://github.com/glaux-eth/glaux/blob/v0.15.0/deploy"
        for before, after in (
            ("New in Glaux `v0.15.0`", "New in Glaux `v0.14.0`"),
            ("local, undeployed [k2 core candidate]", "live [k2 core candidate]"),
            ("frozen `v0.6.0` k1 core remains live", "frozen `v0.15.0` k2 core remains live"),
            ("Local k2 reference candidate", "Frozen k2 reference candidate"),
            ("six frozen `v0.6.0` k1 contracts", "six frozen k2 contracts"),
            ("pinned to the live k1 runtimes", "pinned to the k2 runtimes"),
            ("The live k1 core blocks", "The core blocks"),
            ("The k2 candidate blocks the full `0xef01`", "The k2 candidate blocks the full `0xef0100`"),
            ("`canonical: false`). `GlauxSlhVerifier.sol`", "`canonical: true`). `GlauxSlhVerifier.sol`"),
            ("is unchanged at `2,058 B`", "changed to `2,100 B`"),
            (
                f"[k2 core candidate]({manifest_base}/glaux-k2-testnet-candidate.json)",
                f"[k2 core candidate]({manifest_base}/glaux-k1-testnet-candidate.json)",
            ),
            (
                f"[k1 deployment manifest]({manifest_base}/glaux-k1-testnet-candidate.json)",
                f"[k1 deployment manifest]({manifest_base}/glaux-k2-testnet-candidate.json)",
            ),
        ):
            with self.subTest(before=before):
                self.assert_rejected(before, after)

    def test_added_glaux_drift_even_if_current_claims_remain(self):
        for claim, error in (
            ("Glaux `v0.14.0` is the current release.", "Unexpected Glaux version v0.14.0"),
            ("`@glaux-eth/sdk@0.14.0` is prepared.", "Unexpected SDK version 0.14.0"),
            ("The `v0.15.0` k1 core is frozen.", "Expected v0.6.0 for k1, found v0.15.0"),
            ("The `v0.6.0` k2 candidate is local.", "Expected v0.15.0 for k2, found v0.6.0"),
            (
                "The k2 core candidate is live.",
                "k2 is local and undeployed: k2 core candidate is live",
            ),
            (
                "The k2 core candidate is **live** on four Sepolia testnets.",
                "k2 is local and undeployed: k2 core candidate is live",
            ),
            (
                "The k2 core candidate is **live** on four\nSepolia testnets.",
                "k2 is local and undeployed: k2 core candidate is live",
            ),
            (
                "The k2 core candidate is deployed.",
                "k2 is local and undeployed: k2 core candidate is deployed",
            ),
            ("The deployed k2 core is frozen.", "k2 is local and undeployed: deployed k2"),
            (
                "The k2 core candidate is live on Sepolia (canonical: false).",
                "k2 is local and undeployed: k2 core candidate is live",
            ),
            (
                "The k2 core candidate is deployed nowhere, but the k2 core candidate is live.",
                "k2 is local and undeployed: k2 core candidate is live",
            ),
            (
                "The claim that the k2 core candidate is live is false. The deployed k2 core is frozen.",
                "k2 is local and undeployed: deployed k2",
            ),
        ):
            with self.subTest(claim=claim):
                self.assertEqual(list(check(claim + "\n" + self.readme, self.facts)), [error])
                self.assertEqual(
                    list(check_security(claim + "\n" + self.security, self.facts)), [error]
                )

    def test_accurate_k2_status_is_accepted(self):
        for claim in (
            "The undeployed k2 candidate is not live on Sepolia.",
            "The k2 core candidate is not deployed.",
            "The k2 core candidate is deployed nowhere.",
            "The claim that the k2 core candidate is live is false.",
            "The claim that the k2 core candidate is deployed on Sepolia is untrue.",
            "The k2 core candidate has never been deployed.",
            "The k2 core candidate is not yet live.",
            "The non-live k2 core candidate is frozen.",
        ):
            with self.subTest(claim=claim):
                self.assertEqual(list(check(claim + "\n" + self.readme, self.facts)), [])
                self.assertEqual(list(check_security(claim + "\n" + self.security, self.facts)), [])

    def test_codehash_lock(self):
        self.assert_rejected("pins `50` entries", "pins `49` entries")
        self.assert_rejected("opt-in `GlauxCoa7579Validator`", "opt-in `Glaux7579Adapter`")
        self.assert_rejected("All entries are marked `canonical: false`", "All entries are canonical")
        self.facts["metrics"]["codehash_lock_entries"] = 49
        self.assertTrue(list(check(self.readme, self.facts)))

    def test_sdk_checkout_differs_from_npm(self):
        self.assert_rejected(
            "`@glaux-eth/sdk@0.15.0` is prepared in the repository checkout",
            "`@glaux-eth/sdk@0.15.0` is published on npm",
        )
        self.assert_rejected("npm still serves `0.12.0`", "npm still serves `0.15.0`")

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
        for metric in ("prover_eip8288_vectors", "prover_benchmark_rows"):
            with self.subTest(metric=metric):
                value = metrics[metric]
                self.assert_rejected(f"`{value}`", f"`{value + 1}`")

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
        updated = updated.replace(
            f"[pq-stark-prover](https://github.com/glaux-eth/pq-stark-prover) [`{old}`]",
            "[pq-stark-prover](https://github.com/glaux-eth/pq-stark-prover) [`v9.9.9`]",
        )
        updated = updated.replace(
            f"New in `pq-stark-prover` `{old}`",
            "New in `pq-stark-prover` `v9.9.9`",
        )
        releases["pq-stark-prover"] = "v9.9.9"
        self.assertEqual(list(check(updated, self.facts)), [])

    def test_warning_and_credit(self):
        self.assert_rejected("for testnet use with test funds", "for production use")
        self.assert_rejected("security audits are pending", "security audits are complete")
        self.assertTrue(list(check(self.readme + "extra line", self.facts)))

    def test_anonymity_boundary_required(self):
        self.assert_rejected("only one qualifying signer set", "a few qualifying signer sets")

    def test_security_policy_matches(self):
        self.assertEqual(list(check_security(self.security, self.facts)), [])
        for old in ("v0.5.0", "v0.5.1", "v0.8.0"):
            with self.subTest(old=old):
                stale = self.security.replace(self.facts["releases"]["pq-stark-prover"], old)
                self.assertTrue(list(check_security(stale, self.facts)))
        missing_slh = self.security.replace(self.facts["releases"]["slh-dsa-verifier"], "v9.9.9")
        self.assertTrue(list(check_security(missing_slh, self.facts)))
        for before, after in (
            ("was retired in", "was introduced in"),
            ("Scheme ID `0x05`", "Scheme ID `0x06`"),
        ):
            with self.subTest(before=before):
                changed = self.security.replace(before, after, 1)
                self.assertNotEqual(changed, self.security)
                self.assertTrue(list(check_security(changed, self.facts)))
        for bad_verb in ("added", "introduced"):
            with self.subTest(bad_verb=bad_verb):
                bad_window_eval = self.security.replace(
                    "`v1.2.0` rewrote `QuorumFp4WindowEval`",
                    f"`v1.2.0` {bad_verb} `QuorumFp4WindowEval`",
                )
                self.assertNotEqual(bad_window_eval, self.security)
                self.assertTrue(list(check_security(bad_window_eval, self.facts)))

    def test_security_glaux_release_scope(self):
        for before, after in (
            ("`v0.15.0`", "`v0.14.0`"),
            ("local, undeployed k2 core candidate", "live k2 core candidate"),
            (
                "remains live on four Sepolia testnets (`canonical: false`)",
                "remains live on four Sepolia testnets (`canonical: true`)",
            ),
            ("glaux-eth@protonmail.com", "the maintainer"),
            ("are **unaudited**", "are audited"),
            ("are for testnet use only", "are ready for mainnet use"),
        ):
            with self.subTest(before=before):
                changed = self.security.replace(before, after, 1)
                self.assertNotEqual(changed, self.security)
                self.assertTrue(list(check_security(changed, self.facts)))


if __name__ == "__main__":
    unittest.main()
