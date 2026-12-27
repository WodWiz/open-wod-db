import json, os, glob

from movement_names import movement_name

ROOT = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(ROOT, "data")

def title(s):
    return " ".join(w.capitalize() for w in s.replace("-", " ").replace("_", " ").split())

def same_scheme(movements):
    reps = [tuple(m["reps"]) if isinstance(m.get("reps"), list) else None for m in movements]
    return len(set(reps)) == 1 and reps[0] is not None

def format_movement_line(m):
    name = movement_name(m["exercise"])
    loads = [v for v in (m["load"].get("rx_male"), m["load"].get("rx_female")) if v] if m.get("load") else []
    load = " (" + "/".join(loads) + ")" if loads else ""
    dist = f" {m['distance_m']}m" if m.get("distance_m") else ""
    reps = m.get("reps")
    if isinstance(reps, list):
        reps_str = "-".join(str(r) for r in reps) + " "
    elif isinstance(reps, (int, str)):
        reps_str = f"{reps} "
    else:
        reps_str = ""
    return f"  {reps_str}{name}{dist}{load}".rstrip()

def render_block(fmt, meta, movements):
    """Lines for one format + movements block (header + movement lines)."""
    lines = []
    if fmt == "for_time" and same_scheme(movements):
        scheme = "-".join(str(r) for r in movements[0]["reps"])
        lines.append(f"**{scheme}**")
        for m in movements:
            loads = [v for v in (m["load"].get("rx_male"), m["load"].get("rx_female")) if v] if m.get("load") else []
            load = " (" + "/".join(loads) + ")" if loads else ""
            lines.append(f"  {movement_name(m['exercise'])}{load}")
    else:
        meta = meta or {}
        interval_header = f"**{meta.get('rounds','?')} rounds for time**"
        if meta.get("work_seconds"):
            rest = meta.get("rest_seconds") or meta.get("rest_between_seconds")
            interval_header = f"**{meta.get('rounds','?')} rounds of {meta['work_seconds']} s work" + (f", {rest} s rest**" if rest else "**")
        header = {
            "amrap": f"**AMRAP {meta.get('time_cap_minutes','?')} min**",
            "emom": f"**EMOM {meta.get('total_minutes','?')} min**",
            "interval": interval_header,
            "tabata": f"**Tabata: {meta.get('rounds',8)} rounds of {meta.get('work_seconds',20)} s on, {meta.get('rest_seconds',10)} s off, per movement**",
            "complex": f"**Complex, {meta.get('rounds','?')} rounds**",
            "max_load": "**Max load**",
        }.get(fmt, f"**{title(fmt)}**")
        lines.append(header)
        for m in movements:
            lines.append(format_movement_line(m))
    return lines

def _rest_label(seconds):
    return f"{seconds // 60} min" if seconds % 60 == 0 else f"{seconds} s"

def render_markdown(wod):
    lines = [f"# {wod['name']}", ""]
    if wod.get("description"):
        lines += [wod["description"], ""]
    if wod.get("segments"):
        for seg in wod["segments"]:
            if seg.get("label"):
                lines.append(f"**{seg['label']}**")
            lines += render_block(seg["format"], seg.get("format_meta"), seg["movements"])
            if seg.get("rest_after_seconds"):
                lines.append(f"  *rest {_rest_label(seg['rest_after_seconds'])}*")
            lines.append("")
        if lines[-1] == "":
            lines.pop()
    else:
        lines += render_block(wod["format"], wod.get("format_meta"), wod["movements"])
    lines += ["", f"*Type: {title(wod['format'])} · Category: {title(wod['category'])}*"]
    return "\n".join(lines) + "\n"

all_entries = []
# Every data/<category>/*.json (excludes data/index.json, data/movements.json,
# and data/staging/*). Sorted for deterministic, byte-stable output.
for path in sorted(glob.glob(os.path.join(DATA, "*", "*.json"))):
    if os.path.normpath(os.path.dirname(path)).endswith(os.sep + "staging"):
        continue
    with open(path, encoding="utf-8") as f:
        wod = json.load(f)
    all_entries.append(wod)
    md_path = path.replace(".json", ".md")
    # Force UTF-8 + LF so output is byte-identical on Windows and Linux
    # (default text mode would emit cp1252/CRLF on Windows).
    with open(md_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(render_markdown(wod))

index_path = os.path.join(DATA, "index.json")
with open(index_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump({"count": len(all_entries), "wods": all_entries}, f, indent=2)

print(f"Indexed {len(all_entries)} structured WODs -> {index_path}")
print("Generated matching .md files for each entry.")
