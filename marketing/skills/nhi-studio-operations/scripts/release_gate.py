"""Check presence and consistency of evidence for a NHI STUDIO release."""
import argparse
import json
import re
import subprocess
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qs, urlsplit
from pathlib import Path

BASE = {"source_images", "variant_match", "quality_review", "asset_rights"}

CURRENT = {"stock", "creator_attribution", "checkout_path"}

def exact_target(raw, sku):
    try:
        u = urlsplit(raw)
        marker = parse_qs(u.query, keep_blank_values=True).get("touch_point_product_id", [sku])
        return (u.scheme == "https" and u.netloc in ("www.tiktok.com", "tiktok.com")
                and u.path.rstrip("/") == f"/view/product/{sku}" and marker == [sku])
    except (TypeError, ValueError, AttributeError):
        return False

def observed(proof, max_age, now):
    if not isinstance(proof, dict) or proof.get("result") != "pass":
        return False
    source = proof.get("source")
    if not isinstance(source, str) or not source.startswith(("https://", "asset:")):
        return False
    if len(source.split(":", 1)[1].strip("/ ")) < 4:
        return False
    try:
        at = datetime.fromisoformat(proof.get("observed_at", ""))
        age = now - at
        return timedelta(0) <= age and (max_age is None or age <= max_age)
    except (TypeError, ValueError):
        return False

def examine_video(path):
    if not isinstance(path, str) or not Path(path).is_file():
        return ["video_path must point to a local file"]
    try:
        probe = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", path],
                               capture_output=True, check=True, text=True, timeout=25)
        streams = json.loads(probe.stdout)["streams"]
        visual = next((s for s in streams if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")), {})
        w, h = visual.get("width", 0), visual.get("height", 0)
        errs = [] if w and h and 0.55 <= w/h <= 0.575 else ["video must be vertical 9:16"]
        if not any(s["codec_type"] == "audio" for s in streams):
            return errs + ["video has no audio stream"]
        scan = subprocess.run(["ffmpeg", "-nostdin", "-i", path, "-map", "0:v:0", "-map", "0:a:0",
                               "-af", "volumedetect", "-xerror", "-f", "null", "-"],
                              capture_output=True, check=True, text=True, timeout=90)
        levels = re.findall(r"mean_volume: (-?(?:[0-9.]+|inf)) dB", scan.stderr)
        if not levels or float(levels[-1]) < -55:
            errs.append("audio is effectively silent")
        return errs
    except (OSError, subprocess.SubprocessError, ValueError, KeyError):
        return ["video couldn't be fully analyzed with ffprobe/ffmpeg"]

def check(data, now=None):
    if not isinstance(data, dict):
        return ["manifest must be an object"]
    now = now or datetime.now(timezone.utc)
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
        if not exact_target(data.get("resolved_product_url"), sku):
            errors.append("resolved_product_url must identify the exact TikTok product")
    if media == "video":
        required.update(("playback_review", "audio_review", "music_rights"))
        errors.extend(examine_video(data.get("video_path")))
    if data.get("ai") is True:
        required.add("ai_disclosure")
    evidence = data.get("evidence")
    if not isinstance(evidence, dict):
        return errors + ["evidence must be an object"]
    for key in sorted(required):
        proof = evidence.get(key)
        max_age = timedelta(hours=24) if key in CURRENT else None
        if not observed(proof, max_age, now):
            errors.append(f"missing or invalid evidence: {key}")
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
