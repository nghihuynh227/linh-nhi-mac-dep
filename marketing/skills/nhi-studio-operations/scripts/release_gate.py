"""Check presence and consistency of evidence for a NHI STUDIO release."""
import argparse
import json
import re
from pathlib import Path

BASE = {"source_images", "variant_match", "quality_review", "asset_rights"}

def check(data):
    if not isinstance(data, dict):
        return ["manifest must be an object"]
    errors = []
    sku = data.get("product_id")
    if not isinstance(sku, str) or not re.fullmatch(r"[0-9]{15,22}", sku):
        errors.append("product_id must be a full numeric string")
    if not isinstance(data.get("variant"), str) or not data["variant"].strip():
        errors.append("variant must be specified")
    intent, media = data.get("intent"), data.get("media")
    if intent not in ("affiliate", "brand"):
        errors.append("invalid intent")
    if media not in ("video", "still"):
        errors.append("invalid media")
    if type(data.get("ai")) is not bool:
        errors.append("ai must be true or false")
    required = set(BASE)
    if intent == "affiliate":
        required.update(("creator_attribution", "checkout_path", "stock"))
        if sku != data.get("target_product_id"):
            errors.append("target_product_id does not match product_id")
    if media == "video":
        required.update(("playback_review", "audio_review", "music_rights"))
    if data.get("ai") is True:
        required.add("ai_disclosure")
    evidence = data.get("evidence")
    if not isinstance(evidence, dict):
        return errors + ["evidence must be an object"]
    for key in sorted(required):
        proof = evidence.get(key)
        if not isinstance(proof, str) or not proof.strip():
            errors.append(f"missing {key}")
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        errors = check(json.loads(args.manifest.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps({"status": "blocked" if errors else "evidence-present", "errors": errors}, ensure_ascii=False))
    return 1 if errors else 0

if __name__ == "__main__":
    raise SystemExit(main())
