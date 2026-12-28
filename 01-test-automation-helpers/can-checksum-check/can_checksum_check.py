from dataclasses import dataclass
from pathlib import Path
from typing import List, Sequence, Tuple


@dataclass
class ChecksumCase:
    case_id: str
    arb_id: int
    payload: List[int]
    expect_pass: bool
    note: str


def compute_checksum_8bit(data_bytes: Sequence[int]) -> int:
    """Return 8-bit additive checksum (modulo 256) over preceding payload bytes."""
    return sum(data_bytes) & 0xFF


def validate_payload_checksum(payload: Sequence[int]) -> Tuple[bool, str]:
    """Validate that the final byte matches the 8-bit sum of preceding bytes."""
    if len(payload) < 2:
        return False, "Payload too short (need at least 1 data byte and 1 checksum byte)."

    expected = compute_checksum_8bit(payload[:-1])
    actual = payload[-1] & 0xFF
    if actual == expected:
        return True, f"Valid checksum: expected 0x{expected:02X}, got 0x{actual:02X}."
    return False, f"Checksum mismatch: expected 0x{expected:02X}, got 0x{actual:02X}."


def format_hex(payload: Sequence[int]) -> str:
    return " ".join(f"{b & 0xFF:02X}" for b in payload)


def write_results_md(rows: List[dict], out_path: Path) -> None:
    total = len(rows)
    passed = sum(1 for r in rows if r["case_ok"])
    failed = total - passed
    lines = [
        "# CAN Payload Checksum Validation Results",
        "",
        f"Total cases: {total} | Assertions matched: {passed} | Mismatched: {failed}",
        "",
        "| Case | ID | Payload | Checksum Check | Expected | Result | Detail |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in rows:
        lines.append(
            f"| {r['case_id']} | `0x{r['arb_id']:03X}` | `{r['payload_hex']}` | {r['check_status']} | {r['expected_status']} | {'PASS' if r['case_ok'] else 'FAIL'} | {r['detail']} |"
        )
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    cases = [
        ChecksumCase(
            "TC-01 Valid 8-byte payload",
            0x203,
            [0x10, 0x20, 0x05, 0x01, 0x00, 0x02, 0x04, 0x3C],
            True,
            "Nominal 0x103 -> 0x203 response",
        ),
        ChecksumCase(
            "TC-02 Corrupted checksum byte",
            0x203,
            [0x10, 0x20, 0x05, 0x01, 0x00, 0x02, 0x04, 0x3D],
            False,
            "Fault injection on last byte",
        ),
        ChecksumCase(
            "TC-03 Overflow wrap (mod 256)",
            0x203,
            [0xFF, 0x02, 0x00, 0x00, 0x00, 0x00, 0x00, 0x01],
            True,
            "Wrap-around check",
        ),
        ChecksumCase(
            "TC-04 Short frame (< 2 bytes)",
            0x203,
            [0x10],
            False,
            "Missing checksum byte",
        ),
    ]

    rows = []
    for c in cases:
        ok, detail = validate_payload_checksum(c.payload)
        rows.append({
            "case_id": c.case_id,
            "arb_id": c.arb_id,
            "payload_hex": format_hex(c.payload),
            "check_status": "PASS" if ok else "FAIL",
            "expected_status": "PASS" if c.expect_pass else "FAIL",
            "case_ok": ok == c.expect_pass,
            "detail": detail,
        })

    out_file = Path(__file__).parent / "RESULTS.md"
    write_results_md(rows, out_file)
    matched = sum(1 for r in rows if r["case_ok"])
    print(f"Wrote {out_file} ({matched}/{len(rows)} assertions matched)")
