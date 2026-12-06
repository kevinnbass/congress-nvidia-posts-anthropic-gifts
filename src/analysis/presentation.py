"""Draft plot rendering and short record-based statistical report."""
import html
import math
from inputs import MODES, MODE_CODERS, MONEY_FIELDS, rows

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


WINDOW_LABELS = {"w1": "Oct. 27–Nov. 26", "w2": "Nov. 27–Dec. 4", "both": "Both windows"}


def write_report(path, tables, plans, balance, coverage, args, full_w2):
    from analyze import ALL_ZERO, CELL_FIELDS, FULL, NO_ALIAS, OFFICIAL, PREVIOUS, PRIMARY_CASE, PRIMARY_MONEY, STRICT

    def find(collection, **fields):
        return next((row for row in collection if all(row.get(k) == v for k, v in fields.items())), None)

    def odds_row(data, outcome, *, mode="consensus", variant=FULL, exposure="anthropic_employee_any", stratum="all"):
        return find(data["results_or.tsv"], coding=mode, variant=variant, exposure=exposure, outcome=outcome, stratum=stratum)

    def estimate(row, cells=False):
        if row is None:
            return "unavailable"
        entries = "/".join(str(row[field]) for field in CELL_FIELDS) + " · " if cells else ""
        return f"{entries}{fmt(row['odds_ratio'])} ({interval(row)}), p={fmt(row['fisher_p'])}"

    from inputs import CHICAGO, W2_END, W2_START, W2_UTC_END
    if args.w2_start is None:
        labels = WINDOW_LABELS
    else:
        labels = dict(WINDOW_LABELS, w2=f"{W2_START} to {W2_END}")
    outcomes = ("any_about", PRIMARY_CASE, "critical_given_about")
    primary_mode = {window: next(mode for mode in MODES if set(MODE_CODERS[mode]) <= plan[FULL].coders.keys())
                    for window, plan in plans.items()}
    title = "# Congressional X posts about Jensen Huang, Nvidia and AI chips for China"
    lines = [title + (" (synthetic fixture)" if args.synthetic else ""), ""]
    lines += ["## 1. Any gifts from Anthropic employees and who posted", "",
              "Exposure uses positive employee gifts in the frozen cards record. "
              + ("The primary coding requires agreement from A and B. " if primary_mode["w2"] == "consensus"
                 else f"The second and pooled tables use {primary_mode['w2'].replace('_', ' ')} because both A and B were unavailable together. ")
              + "The first window includes all serving members. "
              + ("The second and pooled windows require both passes on every accepted account, including completion under a verified companion handle. "
                 if args.alias_ruling else "The second and pooled windows require both passes on every target handle. ")
              +
              "Cells show gifts and posted / gifts and no post / no gifts and posted / neither. Each estimate gives the odds ratio, Woolf 95% CI and Fisher p. "
              "The conditional denominator is members with a subject post. A 0.5 correction applies if a cell is zero and both margins vary.", "",
              "| Window | Members | On the subject | Critical or hostile | Critical or hostile among subject posters |",
              "|---|---|---|---|---|"]
    for window, data in tables.items():
        label = labels[window]
        for group, party in (("All", "all"), ("Democrats", "D"), ("Republicans", "R"), ("Independents", "I")):
            reports = [estimate(odds_row(data, o, mode=primary_mode[window], stratum=party), cells=True) for o in outcomes]
            lines.append(f"| {label} | {group} | " + " | ".join(reports) + " |")
    lines += ["## 2. How much members posted", "",
              "Comparisons below give members with gifts first. Subject and critical-post shares use the posts recorded in the window."]
    for window, data in tables.items():
        d = [find(data["results_decomposition.tsv"], coding=primary_mode[window], variant=FULL, stratum="all", group=g)
             for g in ("gifts", "no_gifts")]
        if not all(d):
            continue
        with_gifts, no_gifts = d
        def both(key, fn=fmt):
            return "/".join(fn(r[key]) for r in d)
        lines.append(f"- {labels[window]}. {with_gifts['members_with_subject_post']}/{with_gifts['members']} and "
                     f"{no_gifts['members_with_subject_post']}/{no_gifts['members']} posted on the subject "
                     f"({both('share_with_subject_post', percent)}). Among them, {both('share_critical_given_subject', percent)} posted criticism. "
                     f"Subject posts per 100 members were {both('subject_posts_per_100_members')}, all posts per member {both('all_posts_per_member')}, "
                     f"subject share of all posts {both('share_of_all_posts_on_subject', percent)}, and critical share of subject posts "
                     f"{both('critical_share_of_subject_posts', percent)}.")
    lines += ["## 3. Dose and response", "",
              "Tiers are $0, above $0 to under $10,000, $10,000 to under $50,000, and $50,000 or more. Values are cases/eligible members and the two-sided trend p. "
              "The dose tables contain each share and its Wilson 95% interval."]
    for window, data in tables.items():
        doses = []
        for outcome, label in zip((outcomes[0], outcomes[2], outcomes[1]), ("Subject", "Conditional criticism", "Criticism")):
            tiers = [r for r in data["results_dose.tsv"] if r["coding"] == primary_mode[window] and r["coverage_variant"] == FULL and r["outcome"] == outcome]
            if tiers:
                counts = ", ".join(f"{r['cases']}/{r['n']}" for r in tiers)
                doses.append(f"{label} {counts} (z={fmt(tiers[0]['trend_z'])}, p={fmt(tiers[0]['trend_p'])})")
        if doses:
            lines.append(f"- {labels[window]}. " + ". ".join(doses) + ".")
    lines += ["## 4. What the third coder changes", ""]
    coder_estimates = []
    for mode in ("consensus", "coder_c", "unanimous", "two_of_three"):
        w1 = tables["w1"]
        head = [odds_row(w1, o, mode=mode) for o in outcomes]
        coder_estimates.append(f"{mode.replace('_', ' ')}. Subject {estimate(head[0], True)}. "
                               f"Criticism {estimate(head[1], True)}. Conditional {estimate(head[2], True)}.")
    lines += ["- First window. " + " ".join(coder_estimates[:2]), "- First window. " + " ".join(coder_estimates[2:])]
    selected_f = sum(pid.startswith("F") for pid in full_w2.key)
    selected_g = sum(pid.startswith("G") for pid in full_w2.key)
    batch_sizes = f"{selected_f} in batch F" + (f" and {selected_g} in batch G" if selected_g else "")
    lines += ["", f"Second-window agreement covers {len(full_w2.key)} coded posts, including {batch_sizes}. "
              "Raw agreement / κ (n) is ordered by subject, five-class stance, critical/hostile, intensity and target. "
              "Stance, intensity and target require common about=yes. Pairwise intensity uses quadratic weights. "
              "Fleiss κ is nominal, with raw agreement averaged over pairs.", ""]
    collection = tables["w2"]["agreement.tsv"]
    for comparison in ("A–B", "A–C", "B–C", "A–B–C"):
        scope = "all three coders about=yes" if comparison == "A–B–C" else "both coders about=yes"
        fields = (("about", "all selected posts"), ("stance_hn", scope), ("critical_hostile", "all selected posts"),
                  ("intensity", scope), ("target", scope))
        entries = []
        agreement_groups = [("whole coded input", "Whole set"), ("batch F", "F alone")]
        if selected_g:
            agreement_groups.append(("batch G", "G alone"))
        for cohort, title in agreement_groups:
            chosen = [find(collection, comparison=comparison, field=field, scope=pop, agreement_cohort=cohort) for field, pop in fields]
            displays = [f"{percent(row['raw_agreement'])} / {fmt(row['kappa'])} ({row['n']})" if row else "—" for row in chosen]
            entries.append(f"{title} " + ", ".join(displays))
        lines.append(f"- {comparison}. " + ". ".join(entries) + ".")
    lines += ["## 5. Second-window coverage", ""]
    targets = sum(r["target_handles"] for r in coverage.values())
    target_done = sum(r["target_handles_finished"] for r in coverage.values())
    exclusions = sum(r["handles_in_register"] - r["target_handles"] for r in coverage.values())
    no_target = [r["name"] for r in coverage.values() if not r["target_handles"]]
    rule = "every_target_account_finished" if args.alias_ruling else "every_target_handle_finished"
    rule_only = sum(r[rule] == "yes" and r["every_handle_finished"] == "no" for r in coverage.values())
    w1_posters = [r for r in tables["w1"]["member_table.tsv"] if r["consensus_about"] > 0]
    missed = sum(coverage[r["bioguide"]][rule] == "no" for r in w1_posters)
    lines.append(f"Walks finished for {target_done:,}/{targets:,} target handles, with {targets-target_done} unfinished. "
                 f"The {exclusions} unreachable or rejected register rows have zero saved posts in both windows. "
                 f"The target rule admits {rule_only} more members than the every-register-row rule, including "
                 f"{len(no_target)} with no target handle ({', '.join(no_target) or 'none'}), counted with zero recorded posts. "
                 f"The export holds {sum(r['posts_exported'] for r in coverage.values()):,} posts, with "
                 f"{sum(r['posts_on_topic'] for r in coverage.values()):,} passing the harvest topic screen. "
                 f"Second-window analysis uses complete files for coder(s) {', '.join(full_w2.coders).upper()}.")
    lines += ["", "| Rule | Members | D/R/I | House/Senate | Gift tiers | Any employee gifts |",
              "|---|---|---|---|---|---|"]
    rules = [("every_target_handle_finished", "Accepted register handles"), ("every_handle_finished", "Every register row"),
             ("official_handle_finished", "Official handles")]
    if args.alias_ruling:
        rules = [(rule, "Accepted accounts"), *rules, ("previous_release_member", "Previous release cohort")]
    else:
        rules[0] = ("every_target_handle_finished", "Target")
    for field, label in rules:
        parts = []
        for status in ("covered", "uncovered"):
            def entry(dimension, category):
                return find(balance, definition=field, coverage=status, dimension=dimension, category=category)
            groups = ["/".join(str(entry(dim, c)["members"]) for c in categories) for dim, categories in
                      (("party", ("D", "R", "I")), ("chamber", ("House", "Senate")), ("gifts_tier", ("0", "1", "2", "3")))]
            any_gifts = entry("any_employee_gifts", "yes")
            parts.append([str(entry("all", "all")["members"]), *groups, f"{any_gifts['members']} ({percent(any_gifts['share'])})"])
        lines.append(f"| {label} | " + " | ".join(f"{left} / {right}" for left, right in zip(*parts)) + " |")
    uncovered = sum(r[rule] == "no" for r in coverage.values())
    lines += ["", f"Each balance cell gives covered / uncovered. The {uncovered} target-uncovered members accounted for {missed}/{len(w1_posters)} "
              f"({percent(missed/len(w1_posters) if w1_posters else None)}) first-window subject posters. "
              f"Among those {uncovered} members, {percent(missed/uncovered if uncovered else None)} had a first-window subject post. "
              "Official coverage requires two finished passes on every registered official handle. "
              "The all-member sensitivity zeroes second-window counts for the target-uncovered and retains their first-window records when pooled."]
    lines += ["## 6. Adjusted models and dollar ranks", ""]
    for window, data in tables.items():
        estimates = []
        for outcome in (outcomes[0], outcomes[1]):
            models = data["results_models.tsv"]
            for family, ratio in (("logistic", "OR"), ("count", "RR")):
                model = find(models, coding=primary_mode[window], coverage_variant=FULL, specification="cards", family=family,
                             term=PRIMARY_MONEY, outcome=("about" if outcome == "any_about" else "critical_hostile") if family == "count" else outcome)
                estimates.append(f"{ratio} {fmt(model.get('ratio'))} ({interval(model)})" if model else "unavailable")
        corr = [find(data["results_corr.tsv"], coding=primary_mode[window], variant=FULL, stratum="all", exposure=PRIMARY_MONEY, outcome=o)
                for o in ("about", "about_share")]
        lines.append(f"- {labels[window]}. Subject {' and '.join(estimates[:2])}. Criticism {' and '.join(estimates[2:])}. "
                     f"Spearman ρ for subject count and subject share {', '.join(fmt(r['rho']) if r else 'unavailable' for r in corr)}.")
    lines.append("The model terms represent log(1 + employee dollars), adjusted for party, chamber, committee flags and log(1 + all posts). Parentheses are 95% intervals. "
                 "Tables also include the matched replay and both Nvidia channels.")
    lines += ["## 7. Nvidia-side mirror", ""]
    for window, data in tables.items():
        descriptions = []
        for field, title in (("anthropic_employee_replay_since_2025", "Anthropic employees"),
                             ("nvidia_employee_since_2025", "Nvidia employees"),
                             ("nvidia_lobbyist_since_2025", "Nvidia lobbyists")):
            mirror = [find(data["results_mirror.tsv"], analysis="odds ratio", coding=primary_mode[window], variant=FULL,
                           stratum="all", exposure=field + "_any", outcome=o) for o in ("any_about", PRIMARY_CASE, "any_supportive")]
            descriptions.append(f"{title} subject {estimate(mirror[0])}, criticism {estimate(mirror[1])}, supportive {estimate(mirror[2])}")
        lines.append(f"- {labels[window]}, since Jan. 1, 2025. " + ". ".join(descriptions) + ".")
    lines += ["## 8. Sensitivity and alternative outcomes", ""]
    for window, data in tables.items():
        rows = data["results_robust.tsv"]
        estimates = []
        for prefix, label in (("Exclude pure reposts", "no pure reposts"), ("At most one post", "one per day"),
                              ("full-committee or related", "no committee leaders")):
            row = next((r for r in rows if r.get("analysis") == "odds ratio" and r.get("coding") == primary_mode[window]
                        and r.get("stratum") == "all" and r.get("exposure") == "anthropic_employee_any"
                        and r.get("outcome") == PRIMARY_CASE and prefix in r["variant"]), None)
            if row:
                estimates.append(f"{label} {fmt(row['odds_ratio'])}")
        leave_one = [r["odds_ratio"] for r in rows if r.get("analysis") == "odds ratio" and r.get("coding") == primary_mode[window]
                     and r.get("stratum") == "all" and r.get("exposure") == "anthropic_employee_any"
                     and r.get("outcome") == PRIMARY_CASE and r["variant"].startswith("Exclude #") and r["odds_ratio"] is not None]
        if leave_one:
            estimates.append(f"leave out one top poster {fmt(min(leave_one))}–{fmt(max(leave_one))}")
        admin = odds_row(data, "admin_without_hn", mode=primary_mode[window])
        if admin:
            estimates.append(f"administration criticism on posts without Huang/Nvidia criticism {fmt(admin['odds_ratio'])}")
        if window != "w1":
            variants = [(STRICT, "every register handle finished"), (OFFICIAL, "official coverage"),
                        (ALL_ZERO, "all members with uncovered W2 posts set to zero")]
            if args.alias_ruling:
                variants.extend((label, label) for label in (NO_ALIAS, PREVIOUS))
            for variant, title in variants:
                head = [odds_row(data, o, mode=primary_mode[window], variant=variant) for o in outcomes]
                estimates.append(f"{title}, subject/criticism/conditional " + "/".join(fmt(r['odds_ratio']) if r else "—" for r in head))
        if estimates:
            lines.append(f"- {labels[window]}, ORs. " + ". ".join(estimates) + ".")
    lines += ["## 9. Limits", "",
              "The first-window study has gaps in account, media and repost capture. " f"The second window ends at {W2_UTC_END.astimezone(CHICAGO).isoformat()}, exclusive. Its incomplete "
              "walks may select members by prior posting. Coverage measures walk completion. The topic screen, coded selection and blind codes define the measured outcomes.",
              "The windows differ in duration and event timing. The pooled view combines actual saved counts within members. The top gift decile is calculated within each analysis cohort. Saved repost timing can be inferred from position. "
              "Gifts and posts are observational records, some gift windows overlap the post dates, and named-lobbyist records end in June 2026. Sparse cells and multiple comparisons limit precision.",
              "## 10. Rerun the full harvest", "", *rerun_command(args), ""]
    if args.alias_ruling and args.w2_start is None and {"a", "b"} <= full_w2.coders.keys():
        from inputs import POSTS
        lines += ["## 11. Change from the partial second-window analysis", "",
                  *compare_partial(tables["w2"], plans["w2"], full_w2,
                                   POSTS / "window2/partial_window_headline.tsv", outcomes)]
    lines += ["", "Incomplete account walks, overlap differences and independent source verification of posts and contribution records remain open."]
    report = "\n".join(lines) + "\n"
    count = len(report.splitlines())
    if count > 90:
        raise ValueError(f"Report has {count} lines, over the 90-line limit")
    path.write_text(report, encoding="utf-8")


def compare_partial(data, plans, full_window, baseline, outcomes):
    from analyze import CELL_FIELDS, FULL, PRIMARY_MONEY, STRICT
    from inputs import NEGATIVE
    from methods import odds_fields

    if not {"a", "b"} <= full_window.coders.keys():
        return ["An A/B-consensus comparison with round 2 requires both coders on the same second-window selection."]

    def summarize(records):
        return " / ".join(fmt(r["odds_ratio"]) for r in records)

    def select_reported(records):
        matches = {r["outcome"]: r for r in records if r["coding"] == "consensus" and r["variant"] == FULL
                   and r["stratum"] == "all" and r["exposure"] == "anthropic_employee_any"}
        return [matches[outcome] for outcome in outcomes]

    subject, critical = set(), set()
    for pid, post in full_window.key.items():
        if pid.startswith("E"):
            a, b = (full_window.coders[c][pid] for c in "ab")
            if a["about"] == b["about"] == "yes":
                subject.add(post["bioguide"])
                if a["stance_hn"] in NEGATIVE and b["stance_hn"] in NEGATIVE:
                    critical.add(post["bioguide"])

    def e_estimates(members):
        def counts(eligible, posters):
            group_cells = [0, 0, 0, 0]
            for bio in eligible:
                group_cells[2 * (members[bio][PRIMARY_MONEY] <= 0) + (bio not in posters)] += 1
            return odds_fields(tuple(group_cells))
        return [counts(members, subject), counts(members, critical), counts(subject & members.keys(), critical)]

    before = select_reported(rows(baseline))
    after = select_reported(data["results_or.tsv"])
    strict_e = e_estimates(plans[STRICT].members)
    target_e = e_estimates(plans[FULL].members)
    batches = ", ".join(prefix for prefix in "EFG" if any(pid.startswith(prefix) for pid in full_window.key))
    steps = (f"Partial-window strict (n={sum(int(before[0][f]) for f in CELL_FIELDS)}) {summarize([{**r, 'odds_ratio': float(r['odds_ratio'])} for r in before])}",
             f"full walks, strict and E only (n={len(plans[STRICT].members)}) {summarize(strict_e)}",
             f"accepted accounts with E only (n={len(plans[FULL].members)}) {summarize(target_e)}",
             f"accepted accounts with {batches if 'G' in batches else batches.replace(', ', ' and ')} {summarize(after)}")
    return ["ORs for subject / criticism / conditional criticism, in order. " + ". ".join(steps) + ". "
            "The E-only steps hold coding fixed while changing the walks and the coverage rule. The final step uses the available full-window coding."]


def rerun_command(args):
    return ["Run `python3 -I reproduce.py --analysis-only --out reproduced-analysis` from the repository root."]
