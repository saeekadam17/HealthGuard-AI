import re

RISK_PATTERNS = {
    "absolute cure or guarantee": [r"\bcure(s|d)? (all|every|any)?\s*(disease|cancer|diabetes)", r"\b100%\s*cure\b", r"\bguaranteed cure\b", r"\bpermanent cure\b"],
    "miracle or secret treatment language": [r"\bmiracle cure\b", r"\bsecret remedy\b", r"\bdoctors don't want you to know\b", r"\binstant(ly)? heal(s|ing)?\b"],
    "discouraging professional care": [r"\bstop taking (your )?medication\b", r"\bavoid doctors\b", r"\bnever see a doctor\b", r"\breplace(s|d)? insulin\b"],
    "unsupported certainty": [r"\bscientifically proven\b", r"\bno side effects\b", r"\bworks for everyone\b", r"\b100% safe\b"],
    "conspiracy or urgency cues": [r"\bmainstream medicine is hiding\b", r"\bshare before deleted\b", r"\bthey don't want you to know\b"]
}

def analyze_claim(text, language="Auto-detect / mixed"):
    normalized = re.sub(r"\s+", " ", text.lower()).strip()
    found = []
    reasons = []
    for reason, patterns in RISK_PATTERNS.items():
        matches = []
        for pattern in patterns:
            matches += re.findall(pattern, normalized)
        if matches:
            found.append(reason)
            reasons.append("Contains wording associated with " + reason + ".")
    # Add modest caution signals for claims with absolute wording, not medical truth judgements.
    risk = min(95, 12 + len(found) * 19)
    if len(normalized.split()) < 8:
        risk = min(95, risk + 8)
        reasons.append("The claim is very short, so there is limited context to assess.")
    if not found:
        reasons.append("No predefined high-risk wording patterns were detected in this text.")
        reasons.append("Absence of these patterns does not establish that the claim is accurate.")
    label = "Potentially Misleading" if risk >= 35 else "Needs Verification"
    summary = ("Several high-risk wording patterns were detected. Treat this claim cautiously and verify it using reliable medical sources."
               if found else "No predefined risk phrases were detected. The claim still needs independent verification before being trusted or shared.")
    # Confidence here means strength of rule match, not probability of truth.
    confidence = min(94, 55 + len(found) * 10 + (5 if len(normalized) > 120 else 0))
    return {"label": label, "risk_score": int(risk), "confidence": int(confidence),
            "summary": summary, "reasons": reasons, "signals": found, "language": language}
