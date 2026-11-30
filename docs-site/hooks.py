"""Build hooks for the briefing site.

Copies each experiment's architecture diagram into the site tree so the
published page uses the file from the experiment folder. Also sets the
HTML language to British English, gives header icons a fixed size, and
embeds the stylesheets in each page.
"""

from pathlib import Path
from urllib.parse import urlparse
import re
import shutil

STYLESHEET = re.compile(r'<link rel="stylesheet" href="([^"]+)">')
SVG_TAG = re.compile(r"<svg\b([^>]*)>", re.IGNORECASE)

# Repository path -> path under the MkDocs docs directory.
DIAGRAMS = {
    "experiments/01-foi-complaint-triage/docs/architecture_diagram.png": (
        "experiments/img/01-foi-architecture.png"
    ),
    "experiments/02-consumer-duty-complaint-intake/docs/architecture_diagram.png": (
        "experiments/img/02-consumer-duty-architecture.png"
    ),
    "experiments/03-agent-inventory-atrs-assurance/docs/architecture_diagram.png": (
        "experiments/img/03-agent-inventory-architecture.png"
    ),
    "experiments/04-fca-cryptoasset-readiness/docs/architecture_diagram.png": (
        "experiments/img/04-fca-cryptoasset-architecture.png"
    ),
    "experiments/05-awaabs-law-hazard-triage/docs/architecture_diagram.png": (
        "experiments/img/05-awaabs-architecture.png"
    ),
    "experiments/06-nhs-policy-qa/docs/architecture_diagram.png": (
        "experiments/img/06-nhs-policy-architecture.png"
    ),
    "experiments/07-consultation-themes/docs/architecture_diagram.png": (
        "experiments/img/07-consultation-architecture.png"
    ),
    "experiments/08-uk-pii-redaction-gateway/docs/architecture_diagram.png": (
        "experiments/img/08-uk-pii-architecture.png"
    ),
    "experiments/09-casework-correspondence-draft/docs/architecture_diagram.png": (
        "experiments/img/09-casework-architecture.png"
    ),
    "experiments/10-travel-rule-exception-triage/docs/architecture_diagram.png": (
        "experiments/img/10-travel-rule-architecture.png"
    ),
    "experiments/11-era-2025-hr-assistant/docs/architecture_diagram.png": (
        "experiments/img/11-era-hr-architecture.png"
    ),
    "experiments/12-document-intake/docs/architecture_diagram.png": (
        "experiments/img/12-document-intake-architecture.png"
    ),
    "experiments/13-council-contact-front-door/docs/architecture_diagram.png": (
        "experiments/img/13-council-contact-architecture.png"
    ),
    "experiments/14-agent-architecture-advisor/docs/architecture_diagram.png": (
        "experiments/img/14-architecture.png"
    ),
    "experiments/15-vulnerability-urgency-scanner/docs/architecture_diagram.png": (
        "experiments/img/15-vulnerability-urgency-architecture.png"
    ),
    "experiments/16-kyc-evidence-intake/docs/architecture_diagram.png": (
        "experiments/img/16-kyc-evidence-intake-architecture.png"
    ),
    "experiments/17-invoice-exception-triage/docs/architecture_diagram.png": (
        "experiments/img/17-invoice-exception-architecture.png"
    ),
    "experiments/18-evidence-pack-builder/docs/architecture_diagram.png": (
        "experiments/img/18-evidence-pack-architecture.png"
    ),
    "experiments/19-privacy-impact-assessment/docs/architecture_diagram.png": (
        "experiments/img/19-privacy-impact-assessment-architecture.png"
    ),
    "experiments/20-complaints-root-cause-mi/docs/architecture_diagram.png": (
        "experiments/img/20-complaints-root-cause-mi-architecture.png"
    ),
    "experiments/21-it-service-desk/docs/architecture_diagram.png": (
        "experiments/img/21-it-service-desk-architecture.png"
    ),
    "experiments/22-onchain-alert-sar-drafter/docs/architecture_diagram.png": (
        "experiments/img/22-onchain-alert-sar-architecture.png"
    ),
    "experiments/23-crypto-financial-promotions-prechecker/docs/architecture_diagram.png": (
        "experiments/img/23-crypto-financial-promotions-architecture.png"
    ),
    "experiments/24-agent-use-case-intake/docs/architecture_diagram.png": (
        "experiments/img/24-agent-use-case-intake-architecture.png"
    ),
    "experiments/25-instruction-quality-reviewer/docs/architecture_diagram.png": (
        "experiments/img/25-instruction-quality-reviewer-architecture.png"
    ),
    "experiments/26-skill-selection-evaluator/docs/architecture_diagram.png": (
        "experiments/img/26-skill-selection-evaluator-architecture.png"
    ),
    "experiments/27-tool-contract-review/docs/architecture_diagram.png": (
        "experiments/img/27-tool-contract-review-architecture.png"
    ),
    "experiments/28-prompt-injection-test/docs/architecture_diagram.png": (
        "experiments/img/28-prompt-injection-test-architecture.png"
    ),
    "experiments/29-groundedness-evaluation/docs/architecture_diagram.png": (
        "experiments/img/29-groundedness-evaluation-architecture.png"
    ),
    "experiments/30-agent-regression-test-generator/docs/architecture_diagram.png": (
        "experiments/img/30-agent-regression-test-generator-architecture.png"
    ),
    "experiments/31-agent-cost-capacity/docs/architecture_diagram.png": (
        "experiments/img/31-agent-cost-capacity-architecture.png"
    ),
    "experiments/32-employee-case-intake/docs/architecture_diagram.png": (
        "experiments/img/32-employee-case-intake-architecture.png"
    ),
    "experiments/33-case-bundle-summariser/docs/architecture_diagram.png": (
        "experiments/img/33-case-bundle-summariser-architecture.png"
    ),
    "experiments/34-ehcp-draft-assembler/docs/architecture_diagram.png": (
        "experiments/img/34-ehcp-draft-assembler-architecture.png"
    ),
    "experiments/35-claims-document-triage/docs/architecture_diagram.png": (
        "experiments/img/35-claims-document-triage-architecture.png"
    ),
    "experiments/36-cross-source-validation/docs/architecture_diagram.png": (
        "experiments/img/36-cross-source-validation-architecture.png"
    ),
    "experiments/37-underwriting-submission-summary/docs/architecture_diagram.png": (
        "experiments/img/37-underwriting-submission-summary-architecture.png"
    ),
    "experiments/38-policy-wording-comparison/docs/architecture_diagram.png": (
        "experiments/img/38-policy-wording-comparison-architecture.png"
    ),
    "experiments/39-credit-memo-drafting/docs/architecture_diagram.png": (
        "experiments/img/39-credit-memo-drafting-architecture.png"
    ),
    "experiments/40-customer-self-service/docs/architecture_diagram.png": (
        "experiments/img/40-customer-self-service-architecture.png"
    ),
    "experiments/41-case-summary/docs/architecture_diagram.png": (
        "experiments/img/41-case-summary-architecture.png"
    ),
    "experiments/42-case-routing-assistant/docs/architecture_diagram.png": (
        "experiments/img/42-case-routing-assistant-architecture.png"
    ),
    "experiments/43-response-drafting/docs/architecture_diagram.png": (
        "experiments/img/43-response-drafting-architecture.png"
    ),
    "experiments/44-knowledge-gap-detector/docs/architecture_diagram.png": (
        "experiments/img/44-knowledge-gap-detector-architecture.png"
    ),
    "experiments/45-service-entitlement-explainer/docs/architecture_diagram.png": (
        "experiments/img/45-service-entitlement-explainer-architecture.png"
    ),
    "experiments/46-field-visit-preparation/docs/architecture_diagram.png": (
        "experiments/img/46-field-visit-preparation-architecture.png"
    ),
    "experiments/47-work-order-completion/docs/architecture_diagram.png": (
        "experiments/img/47-work-order-completion-architecture.png"
    ),
    "experiments/48-customer-sentiment-evidence/docs/architecture_diagram.png": (
        "experiments/img/48-customer-sentiment-evidence-architecture.png"
    ),
    "experiments/49-records-classification/docs/architecture_diagram.png": (
        "experiments/img/49-records-classification-architecture.png"
    ),
    "experiments/50-sharepoint-knowledge-curator/docs/architecture_diagram.png": (
        "experiments/img/50-sharepoint-knowledge-curator-architecture.png"
    ),
    "experiments/51-teams-channel-digest/docs/architecture_diagram.png": (
        "experiments/img/51-teams-channel-digest-architecture.png"
    ),
    "experiments/52-word-proposal-drafting/docs/architecture_diagram.png": (
        "experiments/img/52-word-proposal-drafting-architecture.png"
    ),
    "experiments/53-powerpoint-narrative-builder/docs/architecture_diagram.png": (
        "experiments/img/53-powerpoint-narrative-builder-architecture.png"
    ),
    "experiments/54-excel-assumption-review/docs/architecture_diagram.png": (
        "experiments/img/54-excel-assumption-review-architecture.png"
    ),
    "experiments/55-onedrive-document-finder/docs/architecture_diagram.png": (
        "experiments/img/55-onedrive-document-finder-architecture.png"
    ),
    "experiments/56-intranet-content-freshness/docs/architecture_diagram.png": (
        "experiments/img/56-intranet-content-freshness-architecture.png"
    ),
    "experiments/57-collaboration-space-onboarding/docs/architecture_diagram.png": (
        "experiments/img/57-collaboration-space-onboarding-architecture.png"
    ),
    "experiments/58-employee-handbook/docs/architecture_diagram.png": (
        "experiments/img/58-employee-handbook-architecture.png"
    ),
    "experiments/59-new-starter-guide/docs/architecture_diagram.png": (
        "experiments/img/59-new-starter-guide-architecture.png"
    ),
    "experiments/60-manager-one-to-one-prep/docs/architecture_diagram.png": (
        "experiments/img/60-manager-one-to-one-prep-architecture.png"
    ),
    "experiments/61-learning-path-planner/docs/architecture_diagram.png": (
        "experiments/img/61-learning-path-planner-architecture.png"
    ),
    "experiments/62-internal-mobility-explorer/docs/architecture_diagram.png": (
        "experiments/img/62-internal-mobility-explorer-architecture.png"
    ),
    "experiments/63-leave-policy-explainer/docs/architecture_diagram.png": (
        "experiments/img/63-leave-policy-explainer-architecture.png"
    ),
    "experiments/64-job-description-quality/docs/architecture_diagram.png": (
        "experiments/img/64-job-description-quality-architecture.png"
    ),
    "experiments/65-interview-pack-builder/docs/architecture_diagram.png": (
        "experiments/img/65-interview-pack-builder-architecture.png"
    ),
    "experiments/66-workforce-skills-inventory/docs/architecture_diagram.png": (
        "experiments/img/66-workforce-skills-inventory-architecture.png"
    ),
    "experiments/67-contract-clause-review/docs/architecture_diagram.png": (
        "experiments/img/67-contract-clause-review-architecture.png"
    ),
    "experiments/68-regulatory-change-briefing/docs/architecture_diagram.png": (
        "experiments/img/68-regulatory-change-briefing-architecture.png"
    ),
    "experiments/69-policy-control-mapping/docs/architecture_diagram.png": (
        "experiments/img/69-policy-control-mapping-architecture.png"
    ),
    "experiments/70-conflict-of-interest-intake/docs/architecture_diagram.png": (
        "experiments/img/70-conflict-of-interest-intake-architecture.png"
    ),
    "experiments/71-data-retention-decision-support/docs/architecture_diagram.png": (
        "experiments/img/71-data-retention-decision-support-architecture.png"
    ),
    "experiments/72-compliance-obligation-register/docs/architecture_diagram.png": (
        "experiments/img/72-compliance-obligation-register-architecture.png"
    ),
    "experiments/73-control-testing-assistant/docs/architecture_diagram.png": (
        "experiments/img/73-control-testing-assistant-architecture.png"
    ),
    "experiments/74-board-governance-pack/docs/architecture_diagram.png": (
        "experiments/img/74-board-governance-pack-architecture.png"
    ),
    "experiments/75-benefits-information-assistant/docs/architecture_diagram.png": (
        "experiments/img/75-benefits-information-assistant-architecture.png"
    ),
    "experiments/76-charity-grant-application-assistant/docs/architecture_diagram.png": (
        "experiments/img/76-charity-grant-application-assistant-architecture.png"
    ),
    "experiments/77-form-extraction-assistant/docs/architecture_diagram.png": (
        "experiments/img/77-form-extraction-assistant-architecture.png"
    ),
    "experiments/78-document-classification-routing/docs/architecture_diagram.png": (
        "experiments/img/78-document-classification-routing-architecture.png"
    ),
    "experiments/79-document-comparison/docs/architecture_diagram.png": (
        "experiments/img/79-document-comparison-architecture.png"
    ),
    "experiments/80-translation-quality-review/docs/architecture_diagram.png": (
        "experiments/img/80-translation-quality-review-architecture.png"
    ),
    "experiments/81-approval-pack-coordinator/docs/architecture_diagram.png": (
        "experiments/img/81-approval-pack-coordinator-architecture.png"
    ),
    "experiments/82-workflow-exception-assistant/docs/architecture_diagram.png": (
        "experiments/img/82-workflow-exception-assistant-architecture.png"
    ),
    "experiments/83-subject-access-request-assistant/docs/architecture_diagram.png": (
        "experiments/img/83-subject-access-request-assistant-architecture.png"
    ),
    "experiments/84-energy-water-customer-agent/docs/architecture_diagram.png": (
        "experiments/img/84-energy-water-customer-agent-architecture.png"
    ),
    "experiments/85-visit-notes-case-record/docs/architecture_diagram.png": (
        "experiments/img/85-visit-notes-case-record-architecture.png"
    ),
    "experiments/86-meeting-preparation/docs/architecture_diagram.png": (
        "experiments/img/86-meeting-preparation-architecture.png"
    ),
    "experiments/87-financial-crime-alert-review/docs/architecture_diagram.png": (
        "experiments/img/87-financial-crime-alert-review-architecture.png"
    ),
    "experiments/88-executive-kpi-explanation/docs/architecture_diagram.png": (
        "experiments/img/88-executive-kpi-explanation-architecture.png"
    ),
}


def _repo_root(config) -> Path:
    """mkdocs.yml lives in docs-site/, one directory below the repository root."""
    config_path = Path(config.config_file_path).resolve()
    return config_path.parent.parent


def on_pre_build(config, **kwargs):
    root = _repo_root(config)
    docs_dir = Path(config.docs_dir).resolve()
    missing = []
    for src_rel, dest_rel in DIAGRAMS.items():
        src = root / src_rel
        dest = docs_dir / dest_rel
        if not src.is_file():
            missing.append(src_rel)
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
    if missing:
        joined = ", ".join(missing)
        raise FileNotFoundError(
            "Architecture diagram missing from the experiment folder: " + joined
        )


def _size_inline_svgs(html: str) -> str:
    """Icons ship without width or height. With no stylesheet they fill the window."""

    def repl(match: re.Match) -> str:
        attrs = match.group(1)
        if re.search(r"\bwidth\s*=", attrs, re.IGNORECASE):
            return match.group(0)
        return f"<svg{attrs} width=\"24\" height=\"24\">"

    return SVG_TAG.sub(repl, html)


def _stylesheet_path(href: str, html_path: Path, site_dir: Path, site_url: str) -> Path | None:
    """Resolve a stylesheet link to a file inside the built site."""
    if href.startswith(("http://", "https://", "//")):
        return None
    if href.startswith("/"):
        site_path = urlparse(site_url).path if site_url else ""
        prefix = site_path.rstrip("/")
        if prefix and (href == prefix or href.startswith(prefix + "/")):
            relative = href[len(prefix):].lstrip("/")
        else:
            relative = href.lstrip("/")
        css_path = (site_dir / relative).resolve()
    else:
        css_path = (html_path.parent / href).resolve()
    try:
        css_path.relative_to(site_dir)
    except ValueError:
        return None
    if not css_path.is_file():
        return None
    return css_path


def _embed_stylesheets(html: str, html_path: Path, site_dir: Path, site_url: str) -> str:
    """Keep the linked files, and repeat them in the page.

    A failed stylesheet request otherwise leaves the search icon at the
    size of the window. Relative addresses in these files are data URIs,
    so embedding them does not point images at the wrong folder. The 404
    page links stylesheets from the site root, so those are resolved there.
    """

    def repl(match: re.Match) -> str:
        css_path = _stylesheet_path(match.group(1), html_path, site_dir, site_url)
        if css_path is None:
            return match.group(0)
        css = css_path.read_text(encoding="utf-8")
        if "</style>" in css.lower():
            return match.group(0)
        return match.group(0) + "\n<style>\n" + css + "\n</style>"

    return STYLESHEET.sub(repl, html)


def on_post_build(config, **kwargs):
    site_dir = Path(config.site_dir).resolve()
    site_url = config.site_url or ""
    # Publish the hub-root llms.txt at the site root. The same file is also
    # kept in docs/ so MkDocs copies it; this rewrite keeps the published
    # copy identical to the repository root.
    llms = _repo_root(config) / "llms.txt"
    if not llms.is_file():
        raise FileNotFoundError("llms.txt is missing from the repository root")
    shutil.copy2(llms, site_dir / "llms.txt")
    for html_path in site_dir.rglob("*.html"):
        text = html_path.read_text(encoding="utf-8")
        updated = text.replace('<html lang="en"', '<html lang="en-GB"', 1)
        updated = _size_inline_svgs(updated)
        updated = _embed_stylesheets(updated, html_path, site_dir, site_url)
        if updated != text:
            html_path.write_text(updated, encoding="utf-8")
