"""Draft plot rendering and short record-based statistical report."""
import html
import math
from inputs import MONEY_FIELDS

PARTIES = {"D": ("Democrat", "#2663a3", "circle"), "R": ("Republican", "#bb4b38", "triangle"),
           "I": ("Independent", "#725298", "square")}
FOOTER = "Saved X posts and filing records. Draft research, with incomplete account and post coverage."


def axis_geometry(values):
    positive = [dollars for dollars in values if dollars > 0]
    low = math.floor(math.log10(min(positive))) if positive else 0
    high = math.ceil(math.log10(max(positive))) if positive else 2
    high = max(high, low + 1)
    return low - 0.9, low, high


def axis_value(dollars, zero):
    return math.log10(dollars) if dollars > 0 else zero


def tick_dollars(value):
    if value >= 1_000_000:
        return f"${value/1_000_000:g}m"
    if value >= 1_000:
        return f"${value/1_000:g}k"
    return f"${value:g}"


def svg_scatter(path, members, metrics, mode, field):
    width, height = 1060, 620
    x0, x1, y0, y1 = 103, 778, 495, 105
    dollars = {bio: member[field]/100 for bio, member in members.items()}
    zero, low, high = axis_geometry(dollars.values())
    maximum = max(1, max(row["critical_hostile"] for row in metrics.values()))
    max_y = max(3, maximum)
    step = max(1, math.ceil(max_y / 8))
    high_y = math.ceil(max_y / step) * step

    def px(value):
        return x0 + 27 + (value-zero)/(high-zero+0.11)*(x1-x0-27)

    def py(value):
        return y0 - value/(high_y+0.55)*(y0-y1) - 11

    def line(x, y, xx, yy, color="#d7dfe7", extra=""):
        return f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{xx:.2f}" y2="{yy:.2f}" stroke="{color}" {extra}/>'

    def text(x, y, value, size=13, extra=""):
        return f'<text x="{x:g}" y="{y:g}" font-size="{size}" {extra}>{html.escape(value)}</text>'

    def dot(x, y, party, marked=False):
        _, color, shape = PARTIES[party]
        opacity, radius = (1, 5) if marked else (.35, 3.8)
        style = f'fill="{color}" opacity="{opacity:g}"'
        if marked:
            style += ' stroke="#26384b" stroke-width="1.1"'
        if shape == "circle":
            return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius:g}" {style}/>'
        if shape == "square":
            return f'<rect x="{x-radius:.2f}" y="{y-radius:.2f}" width="{2*radius:g}" height="{2*radius:g}" {style}/>'
        return f'<path d="M {x:.2f} {y-radius:.2f} L {x+radius:.2f} {y+radius:.2f} H {x-radius:.2f} Z" {style}/>'

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             "<title>Employee contributions and critical or hostile X posts</title>",
             "<desc>Each mark represents one serving member of Congress. Party is indicated by shape.</desc>",
             f'<metadata>{html.escape("Bioguide identifiers: " + ",".join(members))}</metadata>',
             '<rect width="100%" height="100%" fill="#fff"/>',
             '<g font-family="system-ui, sans-serif" fill="#253647">',
             text(36, 38, "Employee contributions and critical or hostile X posts", 26, 'font-weight="700"'),
             text(37, 64, f"One mark per serving member · {mode.replace('_', ' ').title()} coding · Slight vertical offset for tied marks", 14)]
    for tick in range(0, high_y+1, step):
        y = py(tick)
        parts.extend([line(x0, y, x1, y), text(93, y+4, str(tick), extra='text-anchor="end"')])
    for pos, label in [(zero, "$0"), *((p, tick_dollars(10.0**p)) for p in range(low, high+1))]:
        x = px(pos)
        parts.extend([line(x, y0, x, y0+7, "#627184"), text(x, y0+25, label, extra='text-anchor="middle"')])
    parts.extend([line(x0, y0, x1, y0, "#627184"),
                  line(px((zero+low)/2), y1, px((zero+low)/2), y0, "#a9b6c0", 'stroke-dasharray="4 4"'),
                  text((x0+x1)/2, 552, MONEY_FIELDS[field] + " (log scale with a separate zero tick)", 14, 'text-anchor="middle"'),
                  text(34, (y0+y1)/2, "Critical or hostile posts", 14,
                       f'text-anchor="middle" transform="rotate(-90 34 {(y0+y1)/2:g})"')])
    coords = {}
    for index, (bio, member) in enumerate(members.items()):
        offset = ((index*73) % 111 - 55)/490
        x, y = px(axis_value(dollars[bio], zero)), py(metrics[bio]["critical_hostile"] + offset)
        coords[bio] = (x, y)
        parts.append(dot(x, y, member["party"]))
    leaders = sorted((bio for bio in members if members[bio]["committee_leader"]),
                     key=lambda k: (coords[k][1], -coords[k][0], k))
    parts.append(text(831, 112, "Committee leaders", 14, 'font-weight="700"'))
    for index, bio in enumerate(leaders):
        x, y = coords[bio]
        label_y = 144 + 25*index
        party = members[bio]["party"]
        parts.extend([line(x, y, 825, label_y-4, PARTIES[party][1], 'stroke-opacity=".38" stroke-width=".75"'),
                      dot(x, y, party, True), text(832, label_y, members[bio]["name"], 12)])
    for index, (party, (name, _, _)) in enumerate(PARTIES.items()):
        x = 113 + index*143
        parts.extend([dot(x, 578, party, True), text(x+12, 582, name)])
    parts.extend([text(37, 608, FOOTER, 11), "</g></svg>"])
    path.write_text("\n".join(parts)+"\n", encoding="utf-8")


def svg_dose(path, rows, mode):
    width, height = 900, 530
    x0, x1, y0, y1 = 87, 859, 398, 93
    max_upper = max((row["ci_high"] or 0 for row in rows), default=0)
    maximum = min(1, max(.1, math.ceil(max_upper*10)/10))
    series = ("$0", "Under $10k", "$10k–under $50k", "$50k or more")
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             "<title>Members who posted critically or with hostility, by gift tier</title>",
             '<rect width="100%" height="100%" fill="#fff"/>',
             '<g font-family="system-ui, sans-serif" fill="#253647">',
             '<text x="34" y="38" font-size="24" font-weight="700">Members with a critical or hostile X post</text>',
             f'<text x="35" y="65" font-size="14">{html.escape(mode.replace("_", " ").title())} coding · 95% Wilson intervals</text>']

    def to_y(value):
        return y0 - (y0-y1)*value/maximum

    for j in range(6):
        p = maximum*j/5
        y = to_y(p)
        parts.extend([f'<path d="M {x0} {y:.2f} H {x1}" stroke="#d7dfe7"/>',
                      f'<text x="{x0-10}" y="{y+4:.2f}" text-anchor="end" font-size="13">{p:.0%}</text>'])
    for i, row in enumerate(rows):
        x = x0+(x1-x0)*(i+0.5)/len(rows)
        if row["n"]:
            start = to_y(row["share"])
            lo, hi = to_y(row["ci_low"]), to_y(row["ci_high"])
            parts.extend([f'<rect x="{x-48:.2f}" y="{start:.2f}" width="96" height="{y0-start:.2f}" fill="#448383"/>',
                          f'<path d="M {x:.2f} {hi:.2f} V {lo:.2f} M {x-8:.2f} {hi:.2f} H {x+8:.2f} '
                          f'M {x-8:.2f} {lo:.2f} H {x+8:.2f}" stroke="#253647" stroke-width="1.5"/>'])
        parts.extend([f'<text x="{x:.2f}" y="{y0+29}" text-anchor="middle" font-size="13">{html.escape(series[i])}</text>',
                      f'<text x="{x:.2f}" y="{y0+49}" text-anchor="middle" font-size="12">{row["cases"]} / {row["n"]}</text>'])
    parts.extend(['<text x="473" y="481" text-anchor="middle" font-size="14">Anthropic employee contributions, frozen cards record, all on file</text>',
                  f'<text x="35" y="514" font-size="11">{FOOTER}</text>', "</g></svg>"])
    path.write_text("\n".join(parts)+"\n", encoding="utf-8")


def render_figures(out, members, metrics, mode, dose):
    figdir = out / "figures"
    figdir.mkdir(exist_ok=True)
    base_dose = [row for row in dose if row["coding"] == mode and row["variant"] == "full recorded window"]
    companies = (("anthropic_scatter", "anthropic_employee_all"),
                 ("nvidia_scatter", "nvidia_employee_all"))
    files = []
    for name, field in companies:
        path = figdir / f"{name}.svg"
        svg_scatter(path, members, metrics, mode, field)
        files.append(path)
    path = figdir / "anthropic_dose.svg"
    svg_dose(path, base_dose, mode)
    return [*files, path]


def fmt(value, digits=3):
    return "—" if value is None else f"{value:.{digits}g}"


def percent(value):
    return "—" if value is None else f"{value:.1%}"


def interval(row):
    return "—" if row.get("ci_low") is None else f"{fmt(row['ci_low'])}–{fmt(row['ci_high'])}"


def or_phrase(row):
    return f"OR {fmt(row['odds_ratio'])} (95% CI {interval(row)}, p={fmt(row['fisher_p'])})"


def write_report(path, mode, active, members, selected, dates, gaps, n_full, checks,
                 odds_rows, dose_rows, corr_rows, models, mirror, robust, groups, agreement_rows, synthetic):
    def odds_row(exposure, outcome="any_critical_hostile", stratum="all", coding=mode):
        return next(r for r in odds_rows if r["coding"] == coding and r["exposure"] == exposure
                    and r["outcome"] == outcome and r["stratum"] == stratum)

    lines = ["# X posts about Jensen Huang and Nvidia, and congressional funding", ""]
    if synthetic:
        lines.extend(["**Synthetic coding fixture. The results below are test data.**", ""])
    lines.extend([
        "## 1. Who posted and what the primary comparison shows", "",
        f"The analysis covers {len(members)} serving members and {selected} selected posts. The primary coding is "
        f"{mode.replace('_', ' ')}. Exposure is any positive employee-gift total in the frozen Anthropic cards record.",
        "",
        "| Members | Gifts and posted | Gifts, no post | No gifts, posted | Neither | Odds ratio | 95% CI | Fisher p |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for s, label in (("all", "All"), ("D", "Democrats"), ("R", "Republicans"), ("I", "Independents")):
        row = odds_row("anthropic_employee_any", stratum=s)
        cells = [row[k] for k in ("exposed_case", "exposed_noncase", "unexposed_case", "unexposed_noncase")]
        lines.append(f"| {label} | {' | '.join(map(str, cells))} | {fmt(row['odds_ratio'])} | {interval(row)} | {fmt(row['fisher_p'])} |")
    main = odds_row("anthropic_employee_any")
    upper, lower = main["ci_high"], main["ci_low"]
    if lower is None:
        reading = "The pooled odds ratio is undefined because one margin is constant."
    elif lower <= 1 <= upper:
        reading = "The pooled interval includes 1."
    elif lower > 1:
        reading = "The pooled odds were higher among members with recorded employee gifts."
    else:
        reading = "The pooled odds were lower among members with recorded employee gifts."
    mh = odds_row("anthropic_employee_any", stratum="party_MH")
    lines.extend(["", f"{reading} Mantel–Haenszel across informative parties gives OR {fmt(mh['odds_ratio'])} "
                  f"(95% CI {interval(mh)}). The D/R Breslow–Day heterogeneity test gives p={fmt(mh['interaction_p'])}. "
                  "Intervals use Woolf with 0.5 added to each cell when a cell is zero and both margins vary. "
                  "Fisher’s exact p uses the original cells.",
                  "", "## 2. Dose and response", "",
                  "| Employee gifts | Members | Posted | Share | Mean posts | Mean intensity sum |",
                  "|---|---:|---:|---:|---:|---:|"])
    dose = [row for row in dose_rows if row["coding"] == mode]
    for r, label in zip(dose, ("$0", "Above $0 to under $10,000", "$10,000 to under $50,000", "$50,000 or more")):
        lines.append(f"| {label} | {r['n']} | {r['cases']} | {percent(r['share'])} | "
                     f"{fmt(r['mean_posts'])} | {fmt(r['mean_summed_intensity'])} |")
    lines.extend(["", f"Cochran–Armitage trend across the four tiers gives z={fmt(dose[0]['trend_z'])}, "
                  f"p={fmt(dose[0]['trend_p'])}.", "", "## 3. Rank correlations", ""])

    def corr(source_rows, exposure, outcome, stratum="all"):
        return next(r for r in source_rows if r["coding"] == mode and r["exposure"] == exposure
                    and r["outcome"] == outcome and r["stratum"] == stratum and "rho" in r)

    fields = ("critical_hostile", "sum_intensity", "max_intensity")
    for key, title in (("anthropic_employee_all", "Employee gifts"), ("anthropic_pac", "AnthroPAC"),
                       ("anthropic_lobbyist", "Named Anthropic lobbyists")):
        a = [corr(corr_rows, key, field) for field in fields]
        b = [corr(corr_rows, key, field, "coded_about") for field in fields]
        pairs = lambda rows: ", ".join(f"{fmt(r['rho'])} (p={fmt(r['permutation_p'])})" for r in rows)
        lines.append(f"- {title}. Across all members, ρ for post count, summed intensity and maximum intensity was "
                     f"{pairs(a)}. Among {b[0]['n']} members with an about=yes post, the same values were {pairs(b)}.")
    lines.extend(["", "## 4. Models with party, chamber, committee membership and posting volume", ""])
    for label, exposure, specification in (
        ("Frozen cards employee dollars", "anthropic_employee_all", "cards"),
        ("Replayed Anthropic employee dollars with both Nvidia channels in the model",
         "anthropic_employee_replay_since_2025", "replay_with_nvidia"),
    ):
        pairs = []
        for family in ("logistic", "count"):
            r = next(row for row in models if row["coding"] == mode and row["specification"] == specification
                     and row["term"] == exposure and row["family"] == family)
            pairs.append(f"{r['ratio_kind']} {fmt(r.get('ratio'))} (95% CI {interval(r)}, {r['method']}"
                         f"{', ' + r['status'] if r['status'] != 'estimated' else ''})")
        lines.append(f"- {label}, per unit of log(1 + dollars), yields {' and '.join(pairs)}.")
    lines.append("These are exploratory adjusted estimates. Bias-reduced fits handle groups that have no events. "
                 "Sparse data can leave very wide intervals.")
    lines.extend(["", "## 5. Nvidia mirror on the matched filing basis", ""])
    for key, label in (("anthropic_employee_replay_since_2025", "Anthropic employees, replay"),
                       ("nvidia_employee_since_2025", "Nvidia employees, replay"),
                       ("nvidia_lobbyist_since_2025", "Named Nvidia lobbyists")):
        both = [next(r for r in mirror if r["analysis"] == "odds ratio" and r["coding"] == mode
                     and r["stratum"] == "all" and r["exposure"] == key + "_any" and r["outcome"] == outcome)
                for outcome in ("any_critical_hostile", "any_supportive")]
        correlation = corr(mirror, key, "critical_hostile")
        support_corr = corr(mirror, key, "supportive")
        lines.append(f"- {label}, since Jan. 1, 2025. Critical or hostile {or_phrase(both[0])}, "
                     f"supportive {or_phrase(both[1])}. Dollar correlations with post counts were ρ={fmt(correlation['rho'])} "
                     f"and ρ={fmt(support_corr['rho'])}, respectively.")
    lines.extend(["", "## 6. Sensitivity and administration criticism", ""])
    variants = [r for r in robust if r["analysis"] == "odds ratio" and r["coding"] == mode
                and r["stratum"] == "all" and r["exposure"] == "anthropic_employee_any"
                and r["outcome"] == "any_critical_hostile"]
    practical = [r for r in variants if r["variant"].startswith(("Exclude pure", "At most one", "Exclude 12"))]
    for r in practical:
        label = r["variant"].split(" (")[0]
        lines.append(f"- {label}. {or_phrase(r)}.")
    leave_one = [r["odds_ratio"] for r in variants if r["variant"].startswith("Exclude #") and r["odds_ratio"] is not None]
    if leave_one:
        lines.append(f"- Dropping each of the top {len(leave_one)} posters in turn put the OR between "
                     f"{fmt(min(leave_one))} and {fmt(max(leave_one))}.")
    alternative = " · ".join(f"{k.replace('_', ' ')} OR {fmt(odds_row('anthropic_employee_any', coding=k)['odds_ratio'])}"
                             for k in active if k != mode)
    if alternative:
        lines.append(f"- Coding sensitivity. {alternative}.")
    admin = odds_row("anthropic_employee_any", "any_admin_critical")
    admin_only = odds_row("anthropic_employee_any", "admin_without_hn")
    person = odds_row("anthropic_employee_any", "huang_person_target")
    lines.append(f"- With the outcome limited to posts targeting Huang personally, {or_phrase(person)}.")
    lines.append(f"- Administration criticism gives {or_phrase(admin)}. Restricting it to posts without simultaneous "
                 f"Huang/Nvidia criticism gives {or_phrase(admin_only)}.")
    lines.append(f"- The saved full rosters name {n_full} chairs and ranking members. The twelve-person sensitivity adds "
                 "the chairs and ranking members of House Foreign Affairs’ East Asia panel and Senate Banking’s national security panel.")
    lines.extend(["", "## 7. Coder agreement", ""])
    if len(active) == 1:
        lines.append("One coder file was available. Consensus, cross-coder agreement and either-coder estimates are unavailable.")
    else:
        chosen = [next(r for r in agreement_rows if r["field"] == field and r["population"].startswith(domain))
                  for field, domain in (("about", "all"), ("stance_hn", "both"), ("critical_hostile", "all"),
                                        ("intensity", "both"), ("target", "both"))]
        labels = {"about": "About", "stance_hn": "Huang/Nvidia stance", "critical_hostile": "Critical or hostile",
                  "intensity": "Intensity", "target": "Target"}
        lines.append("Raw agreement and κ by field. " + ". ".join(
            f"{labels[r['field']]} {percent(r['raw_agreement'])} / {fmt(r['kappa'])} (n={r['n']})" for r in chosen) +
            ". Intensity κ is quadratic-weighted. Consensus requires both coders for criticism or hostility and uses the "
            "milder class and lower intensity. The either-coder sensitivity uses the stronger negative class and higher intensity.")
    lines.extend(["", "## 8. Limits", ""])
    absent = sum(m["accounts_collected"] == 0 for m in members.values())
    no_posts = sum(m["posts_all"] == 0 for m in members.values())
    captured = sum(m["posts_all"] for m in members.values())
    reposted = sum(m["posts_reposts"] for m in members.values())
    placed = sum(m["reposts_placed_by_timeline"] for m in members.values())
    unreachable = sum(m["accounts_unreachable"] for m in members.values())
    lines.append(f"The {captured:,} saved posts include {reposted:,} reposts. Dated records run {dates[0]} through {dates[1]} (Chicago dates). "
                 "The original month ends Nov. 26, "
                 "before Huang’s Dec. 1 interview and the Dec. 3 Senate hearing. The study is unaudited. "
                 f"The register lists {unreachable} unreachable member-account pairs and no collected account for {absent} members. "
                 f"The supplied timelines have no saved posts for {no_posts} members.")
    lines.append(f"The collector placed {placed} reposts in-window by timeline position, although their timestamps refer to the original posts. "
                 "The daily sensitivity and first and last dates omit these inferred repost days. Other reposts of older posts may have been missed.")
    lines.append("The baseline came from a topic and keyword screen. About=yes also includes advanced-chip exports to China. "
                 "The money and posts are observational records. Some money windows extend across or beyond the post dates. "
                 "The named-lobbyist records end in June 2026. Multiple comparisons and sparse cells limit precision.")
    if gaps:
        lines.append("Committee covariates omitted for unavailable saved rosters include " + ", ".join(gaps) + ".")
    lines.extend(["", "## 9. Rerun", "",
                  "Use `python3 -I src/analysis/analyze.py --codes-a A.tsv --codes-b B.tsv --key KEY.tsv --posts-all ALL.tsv --out ./analysis`. "
                  "For another window, append both coders’ TSVs, the matching key with fresh PIDs and the all-posts TSV to their "
                  "respective arguments. Give `--accounts` the baseline and later registers; use `--coverage` for a complete-coverage sensitivity. The frozen roster and money "
                  "windows stay anchored to the source files. `src/analysis/verify.py` runs the same command twice and records a byte-comparison receipt.",
                  "", "audit: incomplete the underlying posts study and joined records have no independent source audit for publication."])
    if len(lines) > 80:
        raise ValueError(f"Report has {len(lines)} lines, over the 80-line limit")
    path.write_text("\n".join(lines)+"\n", encoding="utf-8")
