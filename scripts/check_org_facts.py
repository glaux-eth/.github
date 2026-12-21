"""Check the public organization profile against the committed facts, offline."""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GITHUB = "https://github.com/glaux-eth/"
PROVER = "pq-stark-prover"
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
    "tree/main/docs/proofs/issue-46",
    "blob/main/docs/recovery-proof-runbook.md",
    "tree/main/docs/proofs/issue-47",
    "blob/main/docs/proofs/issue-47/live-v060-11155111.json",
}
LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
VERSION = re.compile(r"\bv\d+\.\d+\.\d+\b")


def check_links(readme, facts):
    releases = facts["releases"]
    core = facts["historical_versions"]["prover_core"]
    for repo in ("glaux", "slh-dsa-verifier", PROVER):
        version = releases[repo]
        kind = "tree" if repo == "slh-dsa-verifier" else "releases/tag"
        link = f"[`{version}`]({GITHUB}{repo}/{kind}/{version})"
        if link not in readme:
            yield f"Expected release link {link}"

    core_link = f"[`{core}` core]({GITHUB}{PROVER}/releases/tag/{core})"
    if core_link not in readme:
        yield f"Expected historical soundness reference {core_link}"

    for label, url in LINK.findall(readme):
        if not url.startswith(GITHUB):
            continue
        repo, _, path = url[len(GITHUB):].partition("/")
        if repo not in releases or not path:
            if VERSION.search(path):
                yield f"No release in org-facts.json for {url}"
            continue
        if repo == "glaux" and path in LIVE_DOCS:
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


def check_claims(readme, facts):
    # Keep visible labels and ignore Markdown emphasis and line wrapping.
    plain = LINK.sub(r"\1", readme).replace("`", "").replace("**", "")
    plain = " ".join(plain.split())
    metrics = facts["metrics"]
    q = metrics["blinded_quorum"]
    gas = q["gas_break_even_signers"]
    calldata = q["calldata_break_even_signers"]
    prover = facts["releases"][PROVER]
    deployment = facts["historical_versions"]["glaux_deployments"]

    for pattern in (
        r"\bv0\.5\.0\b", r"\b5,?490,?276\b", r"\b6 signers\b",
        r"passed across all (?:four|4) Sepolia",
        r"ERC-4337[^.]*\b(?:on|across) all (?:four|4) Sepolia",
    ):
        match = re.search(pattern, plain, re.IGNORECASE)
        if match:
            yield f"Stale or misleading claim: {match[0]}"

    for claim in (
        f"{prover} gas model", f"Blinded quorum ({prover})",
        f"frozen at {deployment}", f"Keyless {deployment} probes",
        f"{metrics['verifier_runtime_bytes']:,} B runtime",
        f"{gas} signers (t* = {gas})",
        f"{gas} signers for gas and {calldata} signers for calldata",
        f"wire proof is {q['wire_proof_bytes']:,} B",
        f"signed transaction is {q['signed_tx_bytes']:,} B",
        f"verification costs {q['verify_gas']:,} gas",
        f"down {q['verify_gas_saved']:,} gas ({q['verify_percent_saved']}%)",
        f"execute() call uses {q['execute_gas']:,} gas",
        f"fixture total is {q['estimated_tx_gas']:,} gas",
        f"worst case of {q['worst_case_gas']:,} gas ({q['cap_percent']}% of the EIP-7825 cap of "
        f"{q['eip_7825_cap_gas']:,} gas)",
        f"{q['council_9_of_12_gas_ratio']}×",
        "ERC-4337 bundler estimates met the 500,000 verification gas limit only on "
        "Arbitrum Sepolia, Base Sepolia and OP Sepolia",
        "On Ethereum Sepolia, Candide returned AA13 and Pimlico estimated 714,172 verification gas",
        "Deployless ERC-6492 verification passed on all four Sepolia networks",
        "Unaudited · testnets only · do not use real funds.",
    ):
        if not re.search(r"(?<![\w,.])" + re.escape(claim), plain):
            yield f"Missing or inconsistent claim: {claim}"

    rates = re.findall(r"[\d,]+ gas/sig\b", plain)
    if rates != [f"{metrics['mainnet_gas_per_signature']:,} gas/sig"] * 2:
        yield "Check the Mainnet gas/sig figure in the introduction and repository table"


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
        errors = list(check(readme, facts))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Cannot check organization facts: {exc}", file=sys.stderr)
        return 1
    for error in errors:
        print(f"profile/README.md: {error}", file=sys.stderr)
    if errors:
        return 1
    print("profile/README.md matches org-facts.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
