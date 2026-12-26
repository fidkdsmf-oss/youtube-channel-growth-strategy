"""Writes plan.json (read by the game's Maker) and the calendar table inside 30_DAY_PLAN.md."""
import itertools, json, pathlib
from datetime import date, timedelta

HERE = pathlib.Path(__file__).parent
START = date(2027, 1, 4)  # move this to the day the new channel starts, then run again

TITLES = {
    "walls": ["Which Car Breaks All 10 Walls?", "Wood to Steel: Who Gets Furthest?", "Pick a Car Before the Steel Wall",
              "Only One Car Gets Through 10 Walls", "Small Car vs Heavy Truck: 10 Walls", "Guess Where Your Car Stops",
              "Which One Survives the Last Wall?", "10 Walls, 4 Cars, 1 Winner?", "Can Your Car Beat Concrete?",
              "Who Makes It to the Steel?", "Your Car vs 10 Walls", "The Wall That Stops Everyone?"],
    "gauntlet": ["Which Car Survives EVERYTHING?", "Glass, Hammer, Lava: Pick Your Car", "Only One of These Finishes",
                 "Would Your Car Make It?", "4 Cars, 1 Impossible Road", "Guess the Survivor",
                 "Which One Would You Drive Here?", "Can ANY Car Finish This?", "The Road That Wrecks Cars",
                 "Choose Wisely: Only Some Survive", "Who Reaches the Finish Line?", "Your Car vs The Gauntlet"],
    "lava": ["Which Car Can Jump the Lava?", "Don't Pick the Wrong Car", "Who Clears the Big Jump?",
             "Too Slow = Lava", "4 Cars vs Giant Lava Jump", "Can the Bus Jump This?",
             "Guess Who Lands It", "The Lava Jump Test", "Speed vs Lava: Who Wins?",
             "Would Your Car Clear It?", "One Jump Too Far?", "Pick the Best Jumper"],
    "bridge": ["Which Car Can Cross This Bridge?", "Too Heavy to Cross?", "4 Cars vs The Weakest Bridge",
               "Max 2 Tons: Who Ignores It?", "Will the Bridge Hold Your Car?", "Fast Enough to Beat Gravity?",
               "Guess Which One Falls", "Heavy vs Fast: Bridge Test", "The Bridge Keeps Getting Weaker",
               "Who Makes It Across?", "Pick a Car, Cross the Lava", "Don't Break the Bridge"],
    "boom": ["Which Car Survives the Explosions?", "4 Cars vs The Explosive Road", "Only the Toughest Survives",
             "Boom or Finish?", "Guess Who Gets Blown Up", "Small Car vs Explosions",
             "Your Car vs 3 Blasts", "How Many Blasts Can It Take?", "Pick Your Survivor",
             "The Most Explosive Road", "Who Drives Out Alive?", "Armor Test: Explosions"],
}
QUESTIONS = {
    "walls": ["WHICH ONE BREAKS|ALL 10 WALLS?", "WHERE WILL|YOURS STOP?", "WHO BEATS|THE STEEL?"],
    "gauntlet": ["WHICH ONE|SURVIVES?", "ONLY ONE|WILL WIN?", "CAN IT|SURVIVE?"],
    "lava": ["WHO CAN JUMP|THE LAVA?", "PICK YOUR|JUMPER", "WHO LANDS IT?"],
    "bridge": ["WHO MAKES IT|ACROSS?", "TOO HEAVY?", "WILL IT|HOLD?"],
    "boom": ["WHO SURVIVES|THE BLASTS?", "BOOM OR|FINISH?", "PICK A|SURVIVOR"],
}
CARS = [list(c) for c in itertools.combinations(["mini", "taxi", "super", "monster", "bus"], 4)]
MODES = ["gauntlet", "walls", "lava", "bridge", "boom"]

days, used = [], {m: 0 for m in MODES}
for d in range(30):
    videos = []
    for slot in range(2):
        n = d * 2 + slot
        mode = MODES[(n + d // 5) % 5]
        k = used[mode]
        used[mode] += 1
        videos.append({"mode": mode, "cars": CARS[(k + MODES.index(mode)) % 5], "seed": 1000 + n * 20,
                       "title": TITLES[mode][k % 12], "question": QUESTIONS[mode][k % 3]})
    days.append({"day": d + 1, "date": str(START + timedelta(d)), "videos": videos})
assert max(used.values()) <= 12, "a title would repeat"
(HERE / "plan.json").write_text(json.dumps({"days": days}, indent=1) + "\n")

rows = ["| День | Дата | 12:30 ET (21:30 Дубай) | 18:30 ET (03:30 Дубай, следующий день) |", "|---|---|---|---|"]
for day in days:
    rows.append("| %d | %s | %s | %s |" % (day["day"], day["date"][5:], *["%s · %s" % (v["mode"], v["title"]) for v in day["videos"]]))
doc = HERE / "30_DAY_PLAN.md"
text = doc.read_text()
a, b = "<!-- calendar -->", "<!-- /calendar -->"
doc.write_text(text[: text.index(a) + len(a)] + "\n" + "\n".join(rows) + "\n" + text[text.index(b):])
print("titles per mode:", used)
