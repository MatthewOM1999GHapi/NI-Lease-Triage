import os
from datetime import date

import pandas as pd
import pytest

from valuer import calcs, evidence as ev

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE_XLSX = os.path.join(ROOT, "samples", "belfast_deal_log_SYNTHETIC.xlsx")
SAMPLE_CSV = os.path.join(ROOT, "samples", "belfast_deal_log_SYNTHETIC.csv")


# ---------------------------------------------------------------- append / scout must not overwrite
def test_append_keeps_existing_and_renumbers_without_clashes():
    existing = [ev.blank_comp(ref="C1", description="Deal log A"), ev.blank_comp(ref="C2", description="Deal log B"),
                ev.blank_comp(ref="C7", description="Hand-entered")]
    scout = ev.rows_from_scout(ev.scout_fallback(dict(cls="Office", loc="Belfast", size="3,000", deal=ev.DEAL_TYPES[0])))
    out = ev.append_comps(existing, scout, "add")
    assert [r["description"] for r in out[:3]] == ["Deal log A", "Deal log B", "Hand-entered"]
    assert len(out) == 3 + len(scout)
    refs = [r["ref"] for r in out]
    assert len(set(refs)) == len(refs)
    assert refs[3:] == [f"C{i}" for i in range(8, 8 + len(scout))]
    assert all(r["origin"] == "scout" and r["basis"] == "Asking / quoting" for r in out[3:])


def test_replace_mode_discards_existing():
    out = ev.append_comps([ev.blank_comp(ref="C1")], [ev.blank_comp(description="new")], "replace")
    assert len(out) == 1 and out[0]["ref"] == "C1" and out[0]["description"] == "new"


def test_duplicate_hand_typed_refs_are_fixed():
    out = ev.append_comps([ev.blank_comp(ref="C1"), ev.blank_comp(ref="C1")], [], "add")
    assert len({r["ref"] for r in out}) == 2


def test_subject_from_scout_is_editable_record():
    s = ev.subject_from_scout(dict(cls="Office", loc="Belfast BT1", size="1,500 - 3,000 sq ft", deal=ev.DEAL_TYPES[0]))
    assert s["area_sqft"] == 2250 and "Belfast BT1" in s["description"]
    assert set(s) == set(ev.SUBJECT_KEYS)


# ---------------------------------------------------------------- deal-log import
def test_sample_deal_log_auto_maps_and_imports():
    for f in (SAMPLE_XLSX, SAMPLE_CSV):
        df = ev.read_upload(f, open(f, "rb").read())
        mapping = ev.auto_map(df.columns)
        assert mapping["description"] == "Property Address"
        assert mapping["headline_rent_pa"] == "Rent (£ per annum)"
        assert mapping["rent_free_months"] == "Rent Free (mths)"
        assert mapping["break_years"] == "Tenant Break (yr)"
        rows, warns = ev.apply_mapping(df, mapping)
        assert 25 <= len(rows) <= 30
        cats = [calcs.rics_category(r, date(2026, 12, 2))[0] for r in rows]
        assert cats.count("A") >= 10 and "B" in cats and "C" in cats
        assert any(r["zone_a_psf"] > 0 for r in rows)
        assert any(r["confidential"] for r in rows)
        assert all(r["origin"] == "import" for r in rows)
        assert any("similarity" in w.lower() for w in warns)


def test_import_with_mismatched_headers_needs_manual_mapping():
    df = pd.DataFrame({"Premises": ["12 Example Street"], "Town": ["Belfast BT1"], "Sq Footage": [2000],
                       "Annual Rental": [40000], "Contracted Yrs": [10], "Months Free": [6],
                       "Outcome": ["Signed"], "When": ["2026-08-01"], "Rate ZA": [0]})
    auto = ev.auto_map(df.columns)
    assert auto["description"] == "Premises"
    assert auto["area_sqft"] is None and auto["headline_rent_pa"] is None  # unrecognised headers
    rows, warns = ev.apply_mapping(df, auto)
    assert rows == [] and "required" in warns[0]
    manual = dict(auto, area_sqft="Sq Footage", headline_rent_pa="Annual Rental", term_years="Contracted Yrs",
                  rent_free_months="Months Free", basis="Outcome", date="When")
    rows, _ = ev.apply_mapping(df, manual)
    r = rows[0]
    assert r["area_sqft"] == 2000 and r["headline_rent_pa"] == 40000 and r["rent_free_months"] == 6
    assert r["basis"] == "Completed letting" and r["date"] == date(2026, 8, 1)
    assert r["description"] == "12 Example Street, Belfast BT1"


@pytest.mark.parametrize("text,basis", [("Completed", "Completed letting"), ("Heads agreed", "Agreed terms / under offer"),
                                        ("Quoting", "Asking / quoting"), ("Market commentary", "Market commentary"),
                                        ("", "Completed letting")])
def test_normalise_basis(text, basis):
    assert ev.normalise_basis(text) == basis


# ---------------------------------------------------------------- grid round trip
def test_grid_dataframe_round_trip():
    rows = [ev.blank_comp(ref="C1", description="X", area_sqft=1000, headline_rent_pa=20000, date=date(2026, 5, 1),
                          confidential=True)]
    df = ev.comps_df(rows)
    assert str(df["date"].dtype).startswith("datetime64")
    back = ev.records(df)
    assert back[0]["date"] == date(2026, 5, 1) and back[0]["confidential"] is True and back[0]["area_sqft"] == 1000
    # blank editor rows are dropped
    df.loc[len(df)] = ev.comps_df([ev.blank_comp()]).iloc[0]
    assert len(ev.records(df)) == 1


# ---------------------------------------------------------------- anonymisation
@pytest.mark.parametrize("raw,clean", [
    ("Office — 2nd Floor, 9 Bedford Street, Belfast BT2", "Office — Bedford Street, Belfast BT2"),
    ("Unit 9, Global Point, Ballyhenry Road, Newtownabbey BT36 4TN", "Global Point, Ballyhenry Road, Newtownabbey BT36"),
    ("412 Lisburn Road, Belfast BT9 6GN", "Lisburn Road, Belfast BT9"),
])
def test_anonymise_text(raw, clean):
    assert ev.anonymise_text(raw) == clean


def test_anonymise_comp_removes_tenant_and_notes():
    c = ev.anonymise_comp(ev.blank_comp(description="12 Bedford Street, Belfast BT2 7EP", tenant="Real Co Ltd", notes="side letter"))
    assert c["tenant"] == "" and "side letter" not in c["notes"] and "12" not in c["description"]


# ---------------------------------------------------------------- save / load
def test_job_round_trip():
    subject = ev.blank_subject(description="Grade A office, Belfast BT1", area_sqft=5000, epc="B")
    comps = [ev.blank_comp(ref="C1", description="A", area_sqft=4000, headline_rent_pa=96000, date=date(2026, 9, 1),
                           confidential=True, origin="import")]
    adjustments = {"C1": {"adj_location": 5, "adj_spec": 0, "adj_size": 0, "adj_time": 1.5, "adj_other": 0, "weight": 3,
                          "include": True}}
    text = ev.job_to_json(subject, comps, adjustments, "Office", 24.5, {"growth_pa": 2.0, "discount_rate": 0})
    job = ev.job_from_json(text)
    assert job["asset_class"] == "Office" and job["adopted_override"] == 24.5
    assert job["subject"]["area_sqft"] == 5000 and job["subject"]["epc"] == "B"
    assert job["comps"][0]["date"] == date(2026, 9, 1) and job["comps"][0]["confidential"] is True
    assert job["adjustments"]["C1"]["adj_location"] == 5 and job["adjustments"]["C1"]["include"] is True
    assert job["settings"]["growth_pa"] == 2.0


def test_job_from_json_rejects_other_files():
    with pytest.raises(ValueError):
        ev.job_from_json('{"hello": 1}')


# ---------------------------------------------------------------- samples and pipe parser
def test_sample_packs_load():
    for name in list(ev.SAMPLE_COMPS)[1:]:
        subject, comps, cls = ev.load_sample(name)
        assert subject["area_sqft"] > 0 and len(comps) >= 5 and cls in ev.ASSET_CLASSES
        assert all(c["origin"] == "sample" for c in comps)


def test_import_direct_only_in_subject_submarket():
    f = SAMPLE_CSV
    df = ev.read_upload(f, open(f, "rb").read())
    rows, warns = ev.apply_mapping(df, ev.auto_map(df.columns), direct_submarket="Belfast CBD")
    cbd = [r for r in rows if "Sub-market: Belfast CBD" in r["notes"]]
    other = [r for r in rows if "Sub-market: Belfast CBD" not in r["notes"]]
    assert cbd and all(r["similarity"] == "Direct" for r in cbd)
    assert other and all(r["similarity"] == "Adjacent / indirect" for r in other)
    assert not any("similarity" in w.lower() for w in warns)
