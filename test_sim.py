#!/usr/bin/env python3
"""Sim tests for purchase-register-cleaner (no server). Run: python3 test_sim.py"""
import sys

import purchase_engine

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


CSV = """date,invoice_no,party,gstin,taxable_value,gst_amount,total
2026-11-01,INV-1, acme traders ,27AABCU9603R1ZM,10000,1800,11800
2026-11-01,INV-1,Acme Traders,27AABCU9603R1ZM,10000,1800,11800
2026-11-02,INV-2,Beta Stores,,5000,900,5900
05/11/2026,INV-3,Gamma Mart,27AABCU9603R1ZM,2000,360,2360
2026-11-04,INV-4,Delta Co,BADGSTIN,3000,540,3540
2026-11-05,INV-5,Epsilon Ltd,27AABCU9603R1ZM,,, 
2026-11-06,INV-6,Zeta Traders,27AABCU9603R1ZM,1000,180,1180
"""


def main():
    r = purchase_engine.build(purchase_engine.parse_inputs({"csv_text": CSV}))
    check("total 7", r["total_rows"] == 7)
    check("duplicate rows [2]", r["duplicate_rows"] == [2], str(r["duplicate_rows"]))
    check("duplicate count 1", r["duplicate_count"] == 1)
    check("missing gstin 1", r["missing_gstin_count"] == 1)
    check("missing amount 1", r["missing_amount_count"] == 1)
    check("inconsistent date 1", r["inconsistent_date_count"] == 1)
    check("invalid gstin 1", r["invalid_gstin_format_count"] == 1)
    check("rows with issues 5", r["rows_with_issues"] == 5, str(r["rows_with_issues"]))
    check("cleaned keeps all rows", len(r["cleaned_rows"]) == 7)
    check("party title-cased + trimmed", r["cleaned_rows"][0]["party"] == "Acme Traders")
    check("gstin upper", r["cleaned_rows"][0]["gstin"] == "27AABCU9603R1ZM")
    check("date normalised to ISO", r["cleaned_rows"][3]["date"] == "2026-11-05")
    check("cleaned csv header", r["cleaned_csv"].startswith("date,invoice_no,party,gstin,taxable_value,gst_amount,total"))
    check("cleaned csv has 8 lines", len(r["cleaned_csv"].strip().splitlines()) == 8)
    # valid GSTIN format passes; 14-char string fails
    r2 = purchase_engine.build(purchase_engine.parse_inputs({"csv_text":
        "date,invoice_no,party,gstin,taxable_value,gst_amount,total\n"
        "2026-11-01,INV-1,Acme,27AABCU9603R1ZM,100,18,118\n"
        "2026-11-01,INV-2,Acme,27AABCU9603R1Z,100,18,118\n"}))
    check("short gstin flagged", r2["invalid_gstin_format_count"] == 1)
    check("valid gstin not flagged", r2["rows_with_issues"] == 1)
    # unparseable date flagged, kept as typed
    r3 = purchase_engine.build(purchase_engine.parse_inputs({"csv_text":
        "date,invoice_no,party,gstin,taxable_value,gst_amount,total\n"
        "32/13/2026,INV-1,Acme,27AABCU9603R1ZM,100,18,118\n"}))
    check("bad date counted", r3["unparseable_date_count"] == 1)
    check("bad date kept as typed", r3["cleaned_rows"][0]["date"] == "32/13/2026")
    # validation
    for bad, why in [
        ({"csv_text": ""}, "empty csv"),
        ({"csv_text": "foo,bar\n1,2\n"}, "no known columns"),
        ({"csv_text": "date,invoice_no\n"}, "header only"),
        ({}, "no csv"),
        ("not a dict", "non-dict payload"),
    ]:
        try:
            purchase_engine.parse_inputs(bad)
            check("reject: " + why, False, "no ValueError")
        except ValueError:
            check("reject: " + why, True)
    md = purchase_engine.export_text(r, "md")
    check("export md has cleaned csv", "27AABCU9603R1ZM" in md)
    check("export txt lists issues", "Row 3" in purchase_engine.export_text(r, "txt"))
    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
