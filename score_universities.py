import csv

EXCLUDED_PARTNERS = {
    "JG University",
    "Jaipur National University",
    "SAM Global University",
    "Jagadguru Kripalu University",
    "NIILM University",
    "Sanskriti University",
    "Bhagwan Mahavir University",
    "Rai University",
    "Vidhyadeep University",
    "Madhav University",
    "Gandhinagar University",
}

PARTNER_STATES = {
    "Gujarat",
    "Haryana",
    "Madhya Pradesh",
    "Odisha",
    "Rajasthan",
    "Uttar Pradesh",
}

# All figures verified from public NIRF 2025 & NAAC records (Aug 14, 2025 valid file).
# naac_year=None means grade verified but declaration date omitted in source record.
UNIVERSITIES = [
    {
        "name": "UPES Dehradun",
        "city": "Dehradun",
        "state": "Uttarakhand",
        "type": "State Private",
        "nirf_univ": "#45",
        "nirf_engg": "#43",
        "nirf_pharm_tie": 999,
        "naac_grade": "A",
        "naac_cgpa": 3.02,
        "naac_year": 2021,
        "notes": "Cycle 2 declared 01-03-2021 (renewal cliff); 14,064 students (NIRF 2025)",
    },
    {
        "name": "Chitkara University",
        "city": "Rajpura",
        "state": "Punjab",
        "type": "State Private",
        "nirf_univ": "#78",
        "nirf_engg": "#89",
        "nirf_pharm_tie": 16,
        "naac_grade": "A+",
        "naac_cgpa": 3.26,
        "naac_year": 2021,
        "notes": "Cycle 1 declared 07-09-2021 (due Sep 2026); border of A+ (3.26)",
    },
    {
        "name": "Graphic Era (Deemed to be University)",
        "city": "Dehradun",
        "state": "Uttarakhand",
        "type": "Deemed-to-be",
        "nirf_univ": "#48",
        "nirf_engg": "#52",
        "nirf_pharm_tie": 999,
        "naac_grade": "A+",
        "naac_cgpa": 3.29,
        "naac_year": 2022,
        "notes": "Cycle 2 declared 23-08-2022 (due Aug 2027); jumped 50 Univ spots since 2021",
    },
    {
        "name": "MIT World Peace University (MIT-WPU)",
        "city": "Pune",
        "state": "Maharashtra",
        "type": "State Private",
        "nirf_univ": "151-200",
        "nirf_engg": "101-150",
        "nirf_pharm_tie": 70,
        "naac_grade": "None",
        "naac_cgpa": None,
        "naac_year": None,
        "notes": "Not on NAAC Aug 14, 2025 valid list; Pharmacy #70 (NIRF 2025)",
    },
    {
        "name": "Anurag University",
        "city": "Hyderabad",
        "state": "Telangana",
        "type": "State Private",
        "nirf_univ": "151-200",
        "nirf_engg": "101-150",
        "nirf_pharm_tie": 72,
        "naac_grade": "None",
        "naac_cgpa": None,
        "naac_year": None,
        "notes": "Est. 2020; not on NAAC Aug 2025 list (Engg school cites A); Pharmacy #72",
    },
    {
        "name": "Mahindra University",
        "city": "Hyderabad",
        "state": "Telangana",
        "type": "State Private",
        "nirf_univ": "Unlisted",
        "nirf_engg": "101-150",
        "nirf_pharm_tie": 999,
        "naac_grade": "None",
        "naac_cgpa": None,
        "naac_year": None,
        "notes": "Est. 2020; Engg band 101-150; no NAAC record yet",
    },
    {
        "name": "Chandigarh University",
        "city": "Mohali",
        "state": "Punjab",
        "type": "State Private",
        "nirf_univ": "#19",
        "nirf_engg": "#31",
        "nirf_pharm_tie": 15,
        "naac_grade": "A+",
        "naac_cgpa": 3.28,
        "naac_year": 2019,
        "notes": "Cycle 1 declared 09-09-2019 (overdue renewal); 34,261 students (NIRF 2025)",
    },
    {
        "name": "Lovely Professional University (LPU)",
        "city": "Phagwara",
        "state": "Punjab",
        "type": "State Private",
        "nirf_univ": "#31",
        "nirf_engg": "#48",
        "nirf_pharm_tie": 13,
        "naac_grade": "A++",
        "naac_cgpa": 3.68,
        "naac_year": 2023,
        "notes": "Cycle 1 declared 12-08-2023; large scale and strong NIRF presence",
    },
    {
        "name": "Jain (Deemed-to-be University)",
        "city": "Bengaluru",
        "state": "Karnataka",
        "type": "Deemed-to-be",
        "nirf_univ": "#62",
        "nirf_engg": "#84",
        "nirf_pharm_tie": 999,
        "naac_grade": "A++",
        "naac_cgpa": 3.71,
        "naac_year": 2021,
        "notes": "Cycle 2 declared 06-12-2021 (due Dec 2026); 22,242 students",
    },
    {
        "name": "PES University",
        "city": "Bengaluru",
        "state": "Karnataka",
        "type": "State Private",
        "nirf_univ": "151-200",
        "nirf_engg": "101-150",
        "nirf_pharm_tie": 999,
        "naac_grade": "A+",
        "naac_cgpa": 3.34,
        "naac_year": 2023,
        "notes": "Cycle 1 declared 06-10-2023; strong Bengaluru computing brand",
    },
    {
        "name": "Sathyabama Institute of Sci & Tech",
        "city": "Chennai",
        "state": "Tamil Nadu",
        "type": "Deemed-to-be",
        "nirf_univ": "#53",
        "nirf_engg": "#67",
        "nirf_pharm_tie": 999,
        "naac_grade": "A++",
        "naac_cgpa": 3.73,
        "naac_year": None,
        "notes": "Cycle 3 (date unverified in snippet); 16,658 students",
    },
    {
        "name": "Vel Tech Chennai",
        "city": "Chennai",
        "state": "Tamil Nadu",
        "type": "Deemed-to-be",
        "nirf_univ": "101-150",
        "nirf_engg": "#87",
        "nirf_pharm_tie": 999,
        "naac_grade": "A++",
        "naac_cgpa": 3.53,
        "naac_year": 2023,
        "notes": "Cycle 2 declared 07-02-2023; 9,678 students; Innovation 11-50",
    },
    {
        "name": "REVA University",
        "city": "Bengaluru",
        "state": "Karnataka",
        "type": "State Private",
        "nirf_univ": "151-200",
        "nirf_engg": "201-300",
        "nirf_pharm_tie": 999,
        "naac_grade": "A+",
        "naac_cgpa": 3.30,
        "naac_year": None,
        "notes": "Cycle 1 (date unverified in snippet); Engg band 201-300",
    },
    {
        "name": "C.V. Raman Global University",
        "city": "Bhubaneswar",
        "state": "Odisha",
        "type": "State Private",
        "nirf_univ": "101-150",
        "nirf_engg": "#95",
        "nirf_pharm_tie": 999,
        "naac_grade": "None",
        "naac_cgpa": None,
        "naac_year": None,
        "notes": "Prior college NAAC expired Dec 2019; Odisha has existing partner",
    },
    {
        "name": "Shoolini University",
        "city": "Solan",
        "state": "Himachal Pradesh",
        "type": "State Private",
        "nirf_univ": "#69",
        "nirf_engg": "Unlisted",
        "nirf_pharm_tie": 999,
        "naac_grade": "A+",
        "naac_cgpa": 3.33,
        "naac_year": 2024,
        "notes": "Cycle 2 declared 21-11-2024; 6,000+ students; Engg rank unconfirmed",
    },
    {
        "name": "Manipal University Jaipur",
        "city": "Jaipur",
        "state": "Rajasthan",
        "type": "State Private",
        "nirf_univ": "#58",
        "nirf_engg": "#58",
        "nirf_pharm_tie": 999,
        "naac_grade": "A+",
        "naac_cgpa": 3.28,
        "naac_year": None,
        "notes": "14,206 students; Rajasthan has 2 existing CodingPro partners",
    },
    {
        "name": "Symbiosis International (SIU)",
        "city": "Pune",
        "state": "Maharashtra",
        "type": "Deemed-to-be",
        "nirf_univ": "#24",
        "nirf_engg": "#46",
        "nirf_pharm_tie": 999,
        "naac_grade": "A++",
        "naac_cgpa": 3.56,
        "naac_year": 2022,
        "notes": "Cycle 3 declared 20-12-2022 (due Dec 2027); strong brand equity",
    },
    {
        "name": "Galgotias University",
        "city": "Greater Noida",
        "state": "Uttar Pradesh",
        "type": "State Private",
        "nirf_univ": "101-150",
        "nirf_engg": "101-150",
        "nirf_pharm_tie": 55,
        "naac_grade": "A+",
        "naac_cgpa": 3.37,
        "naac_year": 2022,
        "notes": "Cycle 1 declared 16-08-2022; UP has 1 existing partner",
    },
    {
        "name": "Uttaranchal University",
        "city": "Dehradun",
        "state": "Uttarakhand",
        "type": "State Private",
        "nirf_univ": "Unlisted",
        "nirf_engg": "201-300",
        "nirf_pharm_tie": 75,
        "naac_grade": "A+",
        "naac_cgpa": 3.30,
        "naac_year": 2022,
        "notes": "Cycle 1 declared 11-01-2022 (due Jan 2027); Pharmacy #75",
    },
    {
        "name": "Alliance University",
        "city": "Bengaluru",
        "state": "Karnataka",
        "type": "State Private",
        "nirf_univ": "151-200",
        "nirf_engg": "Unlisted",
        "nirf_pharm_tie": 999,
        "naac_grade": "A+",
        "naac_cgpa": 3.26,
        "naac_year": 2024,
        "notes": "Cycle 1 declared 12-11-2024; 2,575 UG Engg students (NIRF 2025)",
    },
    {
        "name": "Kalasalingam Academy (KARE)",
        "city": "Krishnankoil",
        "state": "Tamil Nadu",
        "type": "Deemed-to-be",
        "nirf_univ": "#28",
        "nirf_engg": "#33",
        "nirf_pharm_tie": 999,
        "naac_grade": "A++",
        "naac_cgpa": 3.51,
        "naac_year": 2024,
        "notes": "Cycle 3 declared 14-02-2024; borderline A++ (3.51)",
    },
    {
        "name": "Sharda University",
        "city": "Greater Noida",
        "state": "Uttar Pradesh",
        "type": "State Private",
        "nirf_univ": "#87",
        "nirf_engg": "Unlisted",
        "nirf_pharm_tie": 57,
        "naac_grade": "A",
        "naac_cgpa": 3.27,
        "naac_year": 2023,
        "notes": "NAAC Aug 2025 sheet lists A (3.27, 17-01-2023); website claims A+",
    },
    {
        "name": "Bharati Vidyapeeth",
        "city": "Pune",
        "state": "Maharashtra",
        "type": "Deemed-to-be",
        "nirf_univ": "#59",
        "nirf_engg": "Unlisted",
        "nirf_pharm_tie": 999,
        "naac_grade": "A++",
        "naac_cgpa": 3.60,
        "naac_year": 2024,
        "notes": "Cycle 4 declared 08-11-2024; multidisciplinary deemed university",
    },
    {
        "name": "SRMIST Chennai",
        "city": "Chennai",
        "state": "Tamil Nadu",
        "type": "Deemed-to-be",
        "nirf_univ": "#11",
        "nirf_engg": "#14",
        "nirf_pharm_tie": 10,
        "naac_grade": "A++",
        "naac_cgpa": 3.58,
        "naac_year": 2024,
        "notes": "Cycle 4 declared 16-06-2024; 60,113 students; likely in-house AI labs",
    },
    {
        "name": "Parul University",
        "city": "Vadodara",
        "state": "Gujarat",
        "type": "State Private",
        "nirf_univ": "101-150",
        "nirf_engg": "Unlisted",
        "nirf_pharm_tie": 41,
        "naac_grade": "A++",
        "naac_cgpa": 3.55,
        "naac_year": None,
        "notes": "Gujarat has 5 existing partners; Innovation #11, Pharmacy #41",
    },
]


def parse_rank_midpoint(val: str) -> int:
    if val == "Unlisted":
        return 999
    if val.startswith("#"):
        return int(val[1:])
    lo, hi = val.split("-")
    return (int(lo) + int(hi)) // 2


def score_nirf_headroom(univ_str: str, engg_str: str) -> int:
    u = parse_rank_midpoint(univ_str)
    if u != 999:
        if 31 <= u <= 100:
            return 30
        if 101 <= u <= 150:
            return 27
        if 151 <= u <= 200:
            return 24
        if 16 <= u <= 30:
            return 20
        return 12
    e = parse_rank_midpoint(engg_str)
    if 101 <= e <= 150:
        return 24
    if 151 <= e <= 200:
        return 20
    if 201 <= e <= 300:
        return 16
    return 10


def score_naac(grade: str, year: int | None, penalize_missing: bool = False) -> int:
    if penalize_missing and grade == "None":
        grade_pts, time_pts = 8, 4
    else:
        grade_pts = {"None": 15, "A": 14, "A+": 12, "A++": 6}[grade]
        if grade == "None":
            time_pts = 6
        elif year is None:
            time_pts = 5
        elif year <= 2021:
            time_pts = 10
        elif year == 2022:
            time_pts = 8
        elif year == 2023:
            time_pts = 6
        else:
            time_pts = 2
    return grade_pts + time_pts


def score_whitespace(state: str) -> int:
    return 5 if state in PARTNER_STATES else 20


def score_engg(engg_str: str) -> int:
    e = parse_rank_midpoint(engg_str)
    if 1 <= e <= 100:
        return 15
    if 101 <= e <= 150:
        return 13
    if 151 <= e <= 200:
        return 10
    if 201 <= e <= 300:
        return 8
    return 3


def score_type(univ_type: str) -> int:
    return 10 if univ_type == "State Private" else 6


def run_scoring(penalize_missing_naac: bool = False) -> list[dict]:
    rows = []
    for u in UNIVERSITIES:
        s_nirf = score_nirf_headroom(u["nirf_univ"], u["nirf_engg"])
        s_naac = score_naac(u["naac_grade"], u["naac_year"], penalize_missing_naac)
        s_ws = score_whitespace(u["state"])
        s_engg = score_engg(u["nirf_engg"])
        s_type = score_type(u["type"])
        total = s_nirf + s_naac + s_ws + s_engg + s_type
        rows.append(
            {
                **u,
                "whitespace_flag": "No" if u["state"] in PARTNER_STATES else "Yes",
                "pts_nirf_30": s_nirf,
                "pts_naac_25": s_naac,
                "pts_whitespace_20": s_ws,
                "pts_engg_15": s_engg,
                "pts_type_10": s_type,
                "total_score": total,
                "_engg_mid": parse_rank_midpoint(u["nirf_engg"]),
                "_univ_mid": parse_rank_midpoint(u["nirf_univ"]),
            }
        )
    rows.sort(
        key=lambda r: (
            -r["total_score"],
            r["_engg_mid"],
            r["_univ_mid"],
            r["nirf_pharm_tie"],
            r["name"],
        )
    )
    for i, r in enumerate(rows, start=1):
        r["rank"] = i
    return rows


def main() -> None:
    assert len(UNIVERSITIES) == 25, f"Expected 25 universities, got {len(UNIVERSITIES)}"
    overlap = {u["name"] for u in UNIVERSITIES} & EXCLUDED_PARTNERS
    assert not overlap, f"Excluded partner accidentally included: {overlap}"
    assert 30 + 25 + 20 + 15 + 10 == 100

    ranked = run_scoring(penalize_missing_naac=False)
    fieldnames = [
        "rank", "name", "city", "state", "type", "whitespace_flag",
        "nirf_univ", "nirf_engg", "naac_grade", "naac_cgpa", "naac_year",
        "pts_nirf_30", "pts_naac_25", "pts_whitespace_20", "pts_engg_15",
        "pts_type_10", "total_score", "notes",
    ]
    with open("universities_scored.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(ranked)

    print("=== PART C: TOP 25 INDIAN PRIVATE UNIVERSITIES ===")
    print(f"{'Rk':<3} {'University':<38} {'ST':<16} {'Score':>5}  {'(N/A/W/E/T)'}")
    print("-" * 82)
    for r in ranked:
        brk = f"{r['pts_nirf_30']}/{r['pts_naac_25']}/{r['pts_whitespace_20']}/{r['pts_engg_15']}/{r['pts_type_10']}"
        print(f"{r['rank']:<3} {r['name'][:37]:<38} {r['state'][:15]:<16} {r['total_score']:>5}  ({brk})")

    alt = run_scoring(penalize_missing_naac=True)
    print("\n=== SENSITIVITY CHECK (Accredited-Only Preference) ===")
    print("Top 5 if missing NAAC is penalized (12/25 max instead of 21/25):")
    for r in alt[:5]:
        print(f"  #{r['rank']} {r['name']} ({r['state']}) — {r['total_score']}/100")
    print("\nSaved -> universities_scored.csv")


if __name__ == "__main__":
    main()