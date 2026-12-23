"""Seed script to populate 'The Missing Diamond' demo case."""
import os
import sys
import httpx

BASE_URL = os.getenv("MYSTERYAI_BASE_URL", "http://localhost")


def main() -> None:
    with httpx.Client(base_url=BASE_URL, timeout=30.0) as client:
        case_resp = client.post(
            "/api/cases",
            json={
                "title": "The Missing Diamond",
                "description": (
                    "A rare diamond disappeared from Room 302 of the Grand Meridian Hotel "
                    "between 8:00 PM and 10:00 PM on November 20, 2026."
                ),
            },
        )
        case_resp.raise_for_status()
        case = case_resp.json()
        case_id = case["id"]
        print(f"Created case: {case['title']} ({case_id})")

        evidence_items = [
            {
                "evidence_type": "witness_statement",
                "source_label": "Witness A (Guest in Room 304)",
                "content": "I saw a maintenance worker near room 302 at approximately 8:30 PM.",
                "observed_at": "2026-11-20T20:30:00Z",
            },
            {
                "evidence_type": "witness_statement",
                "source_label": "Witness B (Floor Attendant)",
                "content": "The corridor was completely empty when I passed at approximately 8:45 PM.",
                "observed_at": "2026-11-20T20:45:00Z",
            },
            {
                "evidence_type": "cctv_report",
                "source_label": "CCTV Camera 3B (East Corridor)",
                "content": "A person entered the corridor at 8:42 PM.",
                "observed_at": "2026-11-20T20:42:00Z",
            },
            {
                "evidence_type": "police_report",
                "source_label": "Hotel Security Report #409",
                "content": "The room was discovered unlocked at approximately 9:15 PM.",
                "observed_at": "2026-11-20T21:15:00Z",
            },
        ]

        for item in evidence_items:
            ev_resp = client.post(f"/api/cases/{case_id}/evidence", json=item)
            ev_resp.raise_for_status()
            print(f"  Added evidence: {item['source_label']}")

        print(f"\nDemo case ready! Open {BASE_URL}/cases/{case_id}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Seed failed: {exc}", file=sys.stderr)
        sys.exit(1)
