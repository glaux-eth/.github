"""Check the public organization profile against the committed facts, offline."""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GITHUB = "https://github.com/glaux-eth/"
PROVER = "pq-stark-prover"
SECURITY_CONTACT = "glaux-eth@protonmail.com"
CONTRACTS = {
    "F": "P256Verifier",
    "V": "GlauxSlhVerifier",
    "C": "GlauxChecks",
    "R": "GlauxCold",
    "I": "GlauxAccount",
    "Entry": "GlauxEntry",
}
# Only the live proof bundles and their runbook use the default branch.
LIVE_DOCS = {
    ("glaux", "tree/main/docs/proofs/issue-46"),
    ("glaux", "blob/main/docs/recovery-proof-runbook.md"),
    ("glaux", "tree/main/docs/proofs/issue-47"),
    ("glaux", "blob/main/docs/proofs/issue-47/live-v060-11155111.json"),
}
LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
VERSION = re.compile(r"\bv\d+\.\d+\.\d+\b")


def check_links(readme, facts):
    releases = facts["releases"]
    core = facts["historical_versions"]["prover_core"]
    for repo in ("glaux", "slh-dsa-verifier", "leansphincs-verifier", PROVER):
        version = releases[repo]
        link = f"[`{version}`]({GITHUB}{repo}/releases/tag/{version})"
        if link not in readme:
            yield f"Expected release link {link}"

    core_link = f"[`{core}` core]({GITHUB}{PROVER}/releases/tag/{core})"
    if core_link not in readme:
        yield f"Expected historical soundness reference {core_link}"

    for label, cut in (("k1 deployment manifest", "k1"), ("k2 core candidate", "k2")):
        url = f"{GITHUB}glaux/blob/{releases['glaux']}/deploy/glaux-{cut}-testnet-candidate.json"
        if f"[{label}]({url})" not in readme:
            yield f"Expected {label} linked to {url}"

    for label, url in LINK.findall(readme):
        if not url.startswith(GITHUB):
            continue
        repo, _, path = url[len(GITHUB):].partition("/")
        if repo not in releases or not path:
            if VERSION.search(path):
                yield f"No release in org-facts.json for {url}"
            continue
        if (repo, path) in LIVE_DOCS:
            continue
        if f"[{label}]({url})" == core_link:
            continue
        ref = re.match(r"(?:releases/tag|blob|tree)/([^/#?]+)", path)
        expected = releases[repo]
        if not ref or ref[1] != expected or any(v != expected for v in VERSION.findall(label)):
            yield f"Expected {repo} {expected} in [{label}]({url})"

    packages = facts["npm"]
    npm_urls = set()
    for name in ("@glaux-eth/sdk", "@glaux-eth/slh-dsa-verifier"):
        version = packages[name]["version"]
        tag = packages[name]["tag"]
        url = f"https://www.npmjs.com/package/{name}/v/{version}"
        npm_urls.add(url)
        if f"[`{name}@{version}`]({url}) ({tag})" not in readme:
            yield f"Expected {name}@{version} ({tag}) linked to {url}"
    for _, url in LINK.findall(readme):
        if url.startswith("https://www.npmjs.com/package/@glaux-eth/") and url not in npm_urls:
            yield f"Unexpected npm link {url}"


def check_addresses(readme, addresses):
    if addresses.keys() != CONTRACTS.keys() or len(set(addresses.values())) != len(CONTRACTS):
        yield "Expected six distinct candidate addresses for F, V, C, R, I and Entry"
        return
    lines = readme.splitlines()
    for role, contract in CONTRACTS.items():
        address = addresses[role]
        if not re.fullmatch(r"0x[0-9a-fA-F]{40}", address):
            yield f"Invalid address for {role} in org-facts.json"
        alias = " (`E`)" if role == "Entry" else ""
        row = f"| `{role}`{alias} | `{contract}` | `{address}` |"
        if row not in lines:
            yield f"Expected deployment row {row}"
    # Exclude short interface IDs and bytecode prefixes.
    for address in re.findall(r"\b0x[0-9a-fA-F]{40}\b", readme):
        if address not in addresses.values():
            yield f"Unknown address {address}"


def glaux_baseline_claims(facts):
    deployment = facts["historical_versions"]["glaux_deployments"]
    release = facts["releases"]["glaux"]
    return (
        f"The frozen {deployment} k1 core remains live on four Sepolia testnets (canonical: false).",
        f"Glaux {release} includes the local, undeployed k2 core candidate (canonical: false).",
    )


def check_glaux_scope(plain, facts):
    # Required claims alone cannot catch contradictory text added beside them.
    release = facts["releases"]["glaux"]
    deployment = facts["historical_versions"]["glaux_deployments"]
    for version in re.findall(r"\bGlaux (v\d+\.\d+\.\d+)\b", plain, re.IGNORECASE):
        if version not in (release, deployment):
            yield f"Unexpected Glaux version {version}"
    for version, cut in re.findall(r"\b(v\d+\.\d+\.\d+) k([12])\b", plain):
        expected = deployment if cut == "1" else release
        if version != expected:
            yield f"Expected {expected} for k{cut}, found {version}"
    sdk_versions = (facts["npm"]["@glaux-eth/sdk"]["version"], release.removeprefix("v"))
    for version in re.findall(r"@glaux-eth/sdk@(\d+\.\d+\.\d+)\b", plain):
        if version not in sdk_versions:
            yield f"Unexpected SDK version {version}"

    status = (
        r"\bk2(?: (?:core|reference|candidate|contracts?))*"
        r" (?:(?:is|are|was|were|has|have|been|remains?|now|already|currently|still|not only) )*"
        r"(?:live|deployed)\b"
    )
    # Match explicit denials before their embedded status claims.
    claims = (
        rf"\b(?:claim|assertion) that (?:the )?{status}"
        r"(?: (?:on|across|to|in)(?: (?!is\b)[\w-]+)+)? is (?:false|untrue)\b"
        r"|\b(?:no|never|not(?: yet)?) (?:live|deployed) k2\b"
        rf"|(?P<positive>{status}(?! nowhere\b)|(?<!\bnon-)\b(?:live|deployed) k2\b)"
    )
    for match in re.finditer(claims, plain, re.IGNORECASE):
        if claim := match["positive"]:
            yield f"k2 is local and undeployed: {claim}"


def check_claims(readme, facts):
    # Keep visible labels and ignore Markdown emphasis and line wrapping.
    plain = LINK.sub(r"\1", readme).replace("`", "").replace("**", "")
    plain = " ".join(plain.split())
    metrics = facts["metrics"]
    q = metrics["blinded_quorum"]
    gas = q["gas_break_even_signers"]
    calldata = q["calldata_break_even_signers"]
    prover = facts["releases"][PROVER]
    glaux = facts["releases"]["glaux"]
    deployment = facts["historical_versions"]["glaux_deployments"]
    slh_core = facts["historical_versions"]["slh_verifier_core"]
    sdk = facts["npm"]["@glaux-eth/sdk"]

    yield from check_glaux_scope(plain, facts)

    for pattern in (
        r"\bv0\.5\.[01]\b", r"\b5,?490,?276\b", r"\b6 signers\b",
        r"passed across all (?:four|4) Sepolia",
        r"ERC-4337[^.]*\b(?:on|across) all (?:four|4) Sepolia",
        r"\bv1\.2\.0\s+(?:add(?:s|ed)|introduc(?:es|ed))\s+QuorumFp4WindowEval\b",
        r"(?:capability fragments|GlauxCapabilityFragmentAccount)[^.]*\bSLH-DSA\b",
    ):
        match = re.search(pattern, plain, re.IGNORECASE)
        if match:
            yield f"Stale or misleading claim: {match[0]}"

    for claim in (
        "cubic blinded gas model", "Blinded quorum (historical cubic baseline)",
        f"New in {PROVER} {prover}",
        f"four pinned draft profiles with {metrics['prover_eip8288_vectors']} offline vectors",
        f"Replays {metrics['prover_benchmark_rows']} rows across three columns",
        f"unchanged from {slh_core}",
        *glaux_baseline_claims(facts),
        f"Local k2 reference candidate and six frozen {deployment} k1 contracts live on 4 Sepolia testnets",
        "Deployment checks and transaction planning stay pinned to the live k1 runtimes.",
        (
            "The live k1 core blocks EIP-7702 delegation targets with the 0xef0100 prefix. "
            "The k2 candidate blocks the full 0xef01 prefix."
        ),
        f"New in Glaux {glaux}",
        f"Keyless {deployment} probes",
        f"codehash.lock pins {metrics['codehash_lock_entries']} entries, including the opt-in GlauxCoa7579Validator",
        "All entries are marked canonical: false.",
        f"GlauxSlhVerifier.sol is unchanged at {metrics['verifier_runtime_bytes']:,} B of runtime bytecode.",
        (
            f"@glaux-eth/sdk@{glaux.removeprefix('v')} is prepared in the repository checkout. "
            f"npm still serves {sdk['version']} as {sdk['tag']}."
        ),
        f"{metrics['verifier_runtime_bytes']:,} B runtime",
        f"{metrics['leansphincs_runtime_bytes']:,} B runtime",
        f"{gas} signers (t* = {gas})",
        f"{gas} signers for gas (t* = {gas}) and {calldata} signers for calldata",
        f"{q['worst_case_gas']:,} worst-case tx gas",
        f"{q['cap_percent']}% of the EIP-7825 cap",
        f"{q['council_9_of_12_gas_ratio']}× in the 2-approval model extrapolation",
        (
            f"{q['safe_9_of_12_gas_ratio']}× against the local 9-approval Safe 1.5.0 benchmark "
            f"({q['safe_9_of_12_worst_case_gas']:,} worst-case gas)"
        ),
        "A policy with only one qualifying signer set, such as unanimity, reveals that set to public observers.",
        (
            "ERC-4337 bundler estimates met the 500,000 verification gas limit only on "
            "Arbitrum Sepolia, Base Sepolia and OP Sepolia"
        ),
        "On Ethereum Sepolia, Candide returned AA13 and Pimlico estimated 714,172 verification gas",
        "Deployless ERC-6492 verification passed on all four Sepolia networks",
        (
            "Glaux account deployments are for testnet use with test funds, and "
            "independent security audits are pending."
        ),
        SECURITY_CONTACT,
    ):
        if not re.search(r"(?<![\w,.])" + re.escape(claim), plain):
            yield f"Missing or inconsistent claim: {claim}"

    rates = re.findall(r"[\d,]+ gas/sig\b", plain)
    if rates != [f"{metrics['mainnet_gas_per_signature']:,} gas/sig"] * 2:
        yield "Check the Mainnet gas/sig figure in the introduction and repository table"

    runtimes = re.findall(r"[\d,]+ B runtime\b", plain)
    expected_runtimes = [
        f"{metrics['verifier_runtime_bytes']:,} B runtime",
        f"{metrics['verifier_runtime_bytes']:,} B runtime",
        f"{metrics['leansphincs_runtime_bytes']:,} B runtime",
    ]
    if runtimes != expected_runtimes:
        yield "Check the verifier runtime sizes in the introduction and repository table"


def check_security(security, facts):
    plain = LINK.sub(r"\1", security).replace("`", "").replace("**", "")
    plain = " ".join(plain.split())
    releases = facts["releases"]
    hist = facts["historical_versions"]

    yield from check_glaux_scope(plain, facts)

    stale = re.search(r"\bv0\.5\.[01]\b", plain)
    if stale:
        yield f"Stale prover release {stale[0]} in SECURITY.md"

    misleading = re.search(
        r"\bv1\.2\.0\s+(?:add(?:s|ed)|introduc(?:es|ed))\s+QuorumFp4WindowEval\b",
        plain,
        re.IGNORECASE,
    )
    if misleading:
        yield f"Inaccurate release attribution in SECURITY.md: {misleading[0]}"

    for expected in (
        *glaux_baseline_claims(facts),
        "GlauxSlhVerifier.sol is unchanged.",
        "All releases, prototypes and deployments are unaudited.",
        "Glaux account deployments are for testnet use only.",
        SECURITY_CONTACT,
        f"{hist['slh_verifier_core']} standalone verifier",
        f"unchanged in {releases['slh-dsa-verifier']}",
        f"core is tagged at {hist['prover_core']}",
        f"Solidity verifier (contracts/src/) is unchanged in {releases[PROVER]}",
        "Calendar-SHRINCS was retired in v2.0.0. Scheme ID 0x05 and its L2 program ID are reserved.",
        f"four pinned draft profiles with {facts['metrics']['prover_eip8288_vectors']} offline vectors",
    ):
        if expected not in plain:
            yield f"Missing or inconsistent claim in SECURITY.md: {expected}"


def check(readme, facts):
    yield from check_links(readme, facts)
    yield from check_addresses(readme, facts["addresses"])
    yield from check_claims(readme, facts)
    last_line = readme.rstrip().splitlines()[-1] if readme.strip() else ""
    if not (
        last_line.startswith("Created and maintained by ")
        and last_line.endswith("([@bernalli](https://github.com/bernalli)).")
    ):
        yield "Expected the maintainer credit as the final line"


def main():
    try:
        facts = json.loads((ROOT / "org-facts.json").read_text(encoding="utf-8"))
        readme = (ROOT / "profile/README.md").read_text(encoding="utf-8")
        security = (ROOT / "SECURITY.md").read_text(encoding="utf-8")
        errors = [f"profile/README.md: {err}" for err in check(readme, facts)]
        errors.extend(f"SECURITY.md: {err}" for err in check_security(security, facts))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Cannot check organization facts: {exc}", file=sys.stderr)
        return 1
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        return 1
    print("profile/README.md and SECURITY.md match org-facts.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
