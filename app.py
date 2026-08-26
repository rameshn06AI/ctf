import os
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = os.environ.get("STARK_SECRET_KEY", "stark-agency-never-mess-with-us-2026")

# Ordered chain of stages. Each stage's flag is intentionally easy to find in
# its own story text -- this CTF is about the ride, not gatekeeping crypto.
STAGES = [
    {"key": "briefing", "title": "S.T.A.R.K. Briefing",        "location": "America",        "flag": "STARK{FIRE_STARTS_HERE}"},
    {"key": "britain1", "title": "Heathrow Landing",            "location": "Britain",        "flag": "STARK{JOLLY_GOOD_LEAD}"},
    {"key": "egypt",    "title": "Cairo Trail",                 "location": "Egypt",          "flag": "STARK{SANDS_OF_A_CLUE}"},
    {"key": "italy",    "title": "Roman Rooftops",               "location": "Italy",          "flag": "STARK{COLOSSEUM_TIP}"},
    {"key": "paris",    "title": "Baguette Break",               "location": "Paris",          "flag": "STARK{CRUMBS_OF_TRUTH}"},
    {"key": "palace",   "title": "Royal Palace Infiltration",    "location": "Britain",        "flag": "STARK{CROWN_LEVEL_ACCESS}"},
    {"key": "techroom", "title": "The Shredder",                 "location": "Palace Tech Room","flag": "STARK{PIECED_TOGETHER}"},
    {"key": "wine",     "title": "Wine Sanctuary",                "location": "The Cellar",     "flag": "STARK{TRAPDOOR_UNLOCKED}"},
    {"key": "finale",   "title": "The Butler Did It",             "location": "Back Home",      "flag": "STARK{IT_WAS_THE_BUTLER}"},
]

STAGE_KEYS = [s["key"] for s in STAGES]
STAGE_BY_KEY = {s["key"]: s for s in STAGES}


def get_progress():
    return session.get("solved", [])


def stage_index(key):
    return STAGE_KEYS.index(key)


def is_unlocked(key):
    idx = stage_index(key)
    if idx == 0:
        return True
    return STAGE_KEYS[idx - 1] in get_progress()


@app.context_processor
def inject_globals():
    return {
        "stages": STAGES,
        "solved": get_progress(),
        "total_stages": len(STAGES),
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/reset")
def reset():
    session.clear()
    flash("Case file wiped. Starting over from scratch.", "info")
    return redirect(url_for("index"))


@app.route("/stage/<key>", methods=["GET", "POST"])
def stage(key):
    if key not in STAGE_BY_KEY:
        return redirect(url_for("index"))

    if not is_unlocked(key):
        flash("That location isn't reachable yet — finish the previous stop first.", "error")
        prev_unlocked = next((s["key"] for s in STAGES if is_unlocked(s["key"]) and s["key"] not in get_progress()), STAGE_KEYS[0])
        return redirect(url_for("stage", key=prev_unlocked))

    current = STAGE_BY_KEY[key]
    already_solved = key in get_progress()

    if request.method == "POST" and not already_solved:
        submitted = request.form.get("flag", "").strip()
        if submitted == current["flag"]:
            solved = get_progress()
            solved.append(key)
            session["solved"] = solved
            already_solved = True
            flash("Flag accepted. Case file updated.", "success")

            idx = stage_index(key)
            if idx + 1 < len(STAGES):
                return redirect(url_for("stage", key=STAGE_KEYS[idx + 1]))
            return redirect(url_for("win"))
        else:
            flash("Incorrect flag. Read the dispatch again, agent.", "error")

    idx = stage_index(key)
    return render_template(
        f"stages/{key}.html",
        stage=current,
        already_solved=already_solved,
        stage_number=idx + 1,
    )


@app.route("/win")
def win():
    if STAGE_KEYS[-1] not in get_progress():
        return redirect(url_for("index"))
    return render_template("win.html")


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
