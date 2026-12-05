"""Every number quoted in report.md, rounded once from the stored values.

  venv/bin/python -I code/report_numbers.py   -> results/tables/report_numbers.json
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

A = json.loads((L.TAB / "analysis.json").read_text())
E = json.loads((L.TAB / "explore_checks.json").read_text())
S = json.loads((L.TAB / "synthetic_checks.json").read_text())
nat = pd.read_csv(L.TAB / "monthly_national.csv", index_col=0)
R = pd.read_csv(L.TAB / "rates_by_period.csv")
pc = lambda x, d=1: round(100 * float(x), d)  # noqa: E731
r2 = lambda x: round(float(x), 2)  # noqa: E731
H = A["H1"]
V3 = E["V3_rule15_only_base_2022_2023"]
N = dict(
    national=dict(L_jun2024=int(nat.loc["2024-06", "L"]), L_jun2025=int(nat.loc["2025-06", "L"]), L_jun2026=int(nat.loc["2026-06", "L"]),
                  L_jan2025=int(nat.loc["2025-01", "L"]), L_feb2025=int(nat.loc["2025-02", "L"]), L_jan2026=int(nat.loc["2026-01", "L"]),
                  L_jun2017=int(nat.loc["2017-06", "L"]), U_jun2024=int(nat.loc["2024-06", "U"]), U_jun2026=int(nat.loc["2026-06", "U"]),
                  T_jun2024=int(nat.loc["2024-06", "T"]), T_jun2026=int(nat.loc["2026-06", "T"]),
                  F=int(H["F"]), F_pct=pc(H["F"] / nat.loc["2024-06", "L"])),
    H1=dict(cells=H["cells"], eligible=H["cells_eligible"], flags=H["flags_window"], flaggable=H["flaggable_window"],
            rate_window=pc(H["rate_window"]), rate_base=pc(H["rate_base"]), flags_base=H["flags_base"], flaggable_base=H["flaggable_base"],
            RR=r2(H["RR"]), RR_ci=[r2(x) for x in H["RR_ci"]], A=r2(H["A"]), A_ci=[r2(x) for x in H["A_ci"]],
            A_boot_valid=H["A_boot_valid"], A_net=r2(H["A_net"]), A_net_ci=[r2(x) for x in H["A_net_ci"]],
            flagged_volume=int(H["flagged_volume"]), verdicts=[H["H1a_verdict"], H["H1b_verdict"], H["H1_verdict"]]),
    H2=dict(verdict=A["H2"]["verdict"], n_named=A["H2"]["n_named_flagged"],
            e={k: {m: pc(v, 1) for m, v in d["e"].items()} for k, d in A["H2"]["districts"].items()},
            thr_pct_drop={k: pc(1 - __import__("math").exp(d["thr"]), 0) for k, d in A["H2"]["districts"].items()}),
    H3=dict(n=A["H3"]["n_tested"], W=r2(A["H3"]["W"]), ci=[r2(x) for x in A["H3"]["ci"]], verdict=A["H3"]["verdict"],
            placebo_W=r2(A["H3"]["placebo_unflagged_falls"]["W"]), placebo_n=A["H3"]["placebo_unflagged_falls"]["n"]),
    synthetic={k: dict(recall=pc(v["recall_median"], 0), base=pc(v["loo_baseline_flag_rate_median"]),
                       clean=pc(v["window_flag_rate_clean_cells_median"]), A_bias=r2(v["A_minus_true_median"]),
                       A_net_bias=round(v["A_net_minus_true_median"], 3), cover_net=pc(v["bootstrap_coverage_net"], 0),
                       A_true=r2(v["A_true_median"])) for k, v in S.items()},
    rates_by_period={r.period: dict(main=pc(r.main_rate), rule15=pc(r.rule15_rate, 0)) for r in R.itertuples()},
    V3=dict(rate_window=pc(V3["rate_window"]), rate_base=pc(V3["rate_base"]), RR=r2(V3["RR"]), RR_ci=[r2(x) for x in V3["RR_ci"]],
            A=r2(V3["A"]), A_net=r2(V3["A_net"]), A_net_ci=[r2(x) for x in V3["A_net_ci"]], flags=V3["flags_window"]),
    main_vs_modern=dict(rate_base=pc(E["main_detector_vs_2022_2023_rate"]["rate_base_2022_2023"]),
                        RR=r2(E["main_detector_vs_2022_2023_rate"]["RR"])),
    V1={k: (r2(v) if isinstance(v, float) else v) for k, v in E["V1_comparable_stock"].items() if k in ("cells_eligible", "A", "A_net", "RR", "RR_ci", "thr_median_pct_drop", "H3_W", "H3_n")},
    V2={k: (r2(v) if isinstance(v, float) else v) for k, v in E["V2_modern_2022_2023"].items() if k in ("cells_eligible", "A", "A_net", "RR", "RR_ci", "thr_median_pct_drop", "H3_W", "H3_n")},
    injection={k: dict(main=pc(v["recall_main_detector"], 1), rule15=pc(v["recall_rule15_only"], 0)) for k, v in E["injection_recall_real_cells"].items()},
    district_rule15={k: (pc(v) if k.startswith("rate") else v) for k, v in E["district_rule15"].items()},
    S1={k: dict(A=r2(v["A"]), RR=r2(v["RR"]), A_net=r2(v["A_net"]), flags=v["flags_window"]) for k, v in A["S1"].items()},
    S2=dict(share_excess=r2(A["S2"]["share_excess"]), share_excess_net=r2(A["S2"]["share_excess_net"])),
    S4=dict(A=r2(A["S4"]["A"]), A_net=r2(A["S4"]["A_net"]), RR=r2(A["S4"]["RR"]), RR_ci=[r2(x) for x in A["S4"]["RR_ci"]],
            flags=A["S4"]["flags_window"], rate_window=pc(A["S4"]["rate_window"]), rate_base=pc(A["S4"]["rate_base"])),
    S5={k: dict(share=pc(v["share_q4_flag_volume_also_flagged"], 0), max_rev=int(v["max_abs_revision"]), months=v["window_months_covered"])
        for k, v in A["S5"].items() if "share_q4_flag_volume_also_flagged" in v},
    S7={k: pc(v) for k, v in A["S7"].items()},
    S9=dict(A=r2(A["S9"]["A"]), RR=r2(A["S9"]["RR"]), RR_ci=[r2(x) for x in A["S9"]["RR_ci"]], A_net=r2(A["S9"]["A_net"]),
            A_net_ci=[r2(x) for x in A["S9"]["A_net_ci"]], rate_window=pc(A["S9"]["rate_window"]), rate_base=pc(A["S9"]["rate_base"]),
            flags=A["S9"]["flags_window"]),
    seasonal={str(y): dict(dec_prev=int(nat.loc[f"{y-1}-12", "L"]), jan=int(nat.loc[f"{y}-01", "L"]), jun=int(nat.loc[f"{y}-06", "L"]),
                           dec_to_jan=int(nat.loc[f"{y}-01", "L"] - nat.loc[f"{y-1}-12", "L"]),
                           jan_to_jun=int(nat.loc[f"{y}-06", "L"] - nat.loc[f"{y}-01", "L"]),
                           jan_to_jun_pct=pc(nat.loc[f"{y}-06", "L"] / nat.loc[f"{y}-01", "L"] - 1, 0)) for y in range(2019, 2027)},
)
N["flagged_feb_jun"] = {str(y): int(sum(A["S6"][f"{y}-{m:02d}"] for m in range(2, 7))) for y in (2025, 2026)}
N["peak_to_jun"] = {str(y): dict(peak_month=str(nat.loc[f"{y}-01":f"{y}-02", "L"].idxmax()), peak=int(nat.loc[f"{y}-01":f"{y}-02", "L"].max()),
                                 fall=int(nat.loc[f"{y}-01":f"{y}-02", "L"].max() - nat.loc[f"{y}-06", "L"])) for y in (2025, 2026)}
(L.TAB / "report_numbers.json").write_text(json.dumps(N, indent=1))
print(json.dumps(N, indent=1))
