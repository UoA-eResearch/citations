"""Every number the report quotes, rounded once from analysis.json / explore_checks.json (percent = expm1(r) * 100).

  python3 -I code/numbers.py   -> results/tables/report_numbers.json
"""
import json
import math
from pathlib import Path

TAB = Path(__file__).resolve().parents[1] / "results" / "tables"
A = json.loads((TAB / "analysis.json").read_text())
E = json.loads((TAB / "explore_checks.json").read_text())
p = lambda r: round(math.expm1(r) * 100, 1)  # noqa: E731
pp = lambda r: round(r * 100, 1)  # noqa: E731  difference of log ratios, in log points (~percentage points)


def blk(o):
    return dict(pct=p(o["median"]), lo=p(o["ci"][0]), hi=p(o["ci"][1]), n=o["n"], edbs=o.get("edbs"))


N = dict(
    H1=blk(A["H1"]) | dict(r=round(A["H1"]["median"], 4), r_ci=[round(x, 4) for x in A["H1"]["ci"]],
                           share_over=round(A["H1"]["share_over"] * 100), off10=round(A["H1"]["share_off_by_10pct"] * 100),
                           mabs=p(A["H1"]["median_abs"])),
    H2=blk(A["H2"]) | dict(r=round(A["H2"]["median"], 4), r_ci=[round(x, 4) for x in A["H2"]["ci"]],
                           share_over=round(A["H2"]["share_over"] * 100), off10=round(A["H2"]["share_off_by_10pct"] * 100),
                           mabs=p(A["H2"]["median_abs"]), match=round(A["H2"]["match_rate"] * 100, 1)),
    H3=dict(diff=pp(A["H3"]["diff"]), lo=pp(A["H3"]["ci"][0]), hi=pp(A["H3"]["ci"][1]), r=round(A["H3"]["diff"], 4),
            r_ci=[round(x, 4) for x in A["H3"]["ci"]], con=p(A["H3"]["median_constrained"]), unc=p(A["H3"]["median_unconstrained"]),
            n_con=A["H3"]["n_constrained"], n_unc=A["H3"]["n_unconstrained"], n_unk=A["H3"]["n_unknown"]),
    S1_H2=blk(A["S1"]["H2"]),
    S2={h: blk(o) for h, o in A["S2"].items()},
    S3_vint={v: p(x) for v, x in A["S3"]["by_vintage"].items()},
    S3_excl=blk(A["S3"]["H1_excl_2020_2021"]),
    S4=dict(over=A["S4"]["n_over"], under=A["S4"]["n_under"], p=round(A["S4"]["sign_test_p"], 2),
            lo=min(A["S4"]["per_edb"].items(), key=lambda kv: kv[1]), hi=max(A["S4"]["per_edb"].items(), key=lambda kv: kv[1])),
    S5=dict(n=A["S5"]["n"], icpt=p(A["S5"]["intercept"]), icpt_lo=p(A["S5"]["intercept_ci"][0]), icpt_hi=p(A["S5"]["intercept_ci"][1]),
            slope=pp(A["S5"]["slope_per_100hdd"]), slope_lo=pp(A["S5"]["slope_ci"][0]), slope_hi=pp(A["S5"]["slope_ci"][1])),
    S6=blk(A["S6"]), S7=blk(A["S7"]),
    E1_H2=blk(E["E1_H2_targets_2018_2024"]),
    E1_H3=dict(diff=pp(E["E1_H3_targets_2018_2024"]["diff"]), lo=pp(E["E1_H3_targets_2018_2024"]["ci"][0]), hi=pp(E["E1_H3_targets_2018_2024"]["ci"][1])),
    E2_S6=dict(diff=pp(E["E2_H3_S6_capacity_unchanged"]["diff"]), lo=pp(E["E2_H3_S6_capacity_unchanged"]["ci"][0]), hi=pp(E["E2_H3_S6_capacity_unchanged"]["ci"][1])),
    E2_S7=dict(diff=pp(E["E2_H3_S7_no_new_substation"]["diff"]), lo=pp(E["E2_H3_S7_no_new_substation"]["ci"][0]), hi=pp(E["E2_H3_S7_no_new_substation"]["ci"][1]),
               n_con=E["E2_H3_S7_no_new_substation"]["n_constrained"]),
    E3=[dict(band=b["band"], n=b["n"], pct=p(b["median_r"]), flagged=round(b["share_constrained"] * 100)) for b in E["E3_by_util5_band"]],
    E3_lt1=dict(diff=pp(E["E3_H3_within_util5_lt_1"]["diff"]), lo=pp(E["E3_H3_within_util5_lt_1"]["ci"][0]), hi=pp(E["E3_H3_within_util5_lt_1"]["ci"][1])),
    E3_ge1=dict(diff=pp(E["E3_H3_within_util5_ge_1"]["diff"]), lo=pp(E["E3_H3_within_util5_ge_1"]["ci"][0]), hi=pp(E["E3_H3_within_util5_ge_1"]["ci"][1])),
    E4={h: dict(old=blk(o["v2013_2021"]), new=blk(o["v2022_plus"])) for h, o in E["E4_vintage_era"].items()},
    E5={k: [round(x, 4) for x in v] for k, v in E["E5_98.5pct_intervals"].items()},
    E6=E["E6_firm_capacity_drop"],
    E7={y: {v: p(x["median"]) for v, x in o.items()} for y, o in E["E7_same_target_by_vintage"].items()},
    S8_seal=A["S8"]["seal"],
)
(TAB / "report_numbers.json").write_text(json.dumps(N, indent=1))
print(json.dumps(N, indent=0)[:6000])
