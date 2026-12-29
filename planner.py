"""A little 2027 planner that opens in your browser.

Start it with:  python cute_planner_web.py
Stop it with:   Ctrl+C
"""
import json
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

# everything you write is stored in this file, next to the script
SAVE_FILE = Path(__file__).with_name("planner_2027_data.json")
ADDRESS = "127.0.0.1:8027"

# the whole website: style, layout and behaviour
PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>My 2027 Planner</title>
<link href="https://fonts.googleapis.com/css2?family=Caveat:wght@600;700&family=Nunito:wght@400;700&display=swap" rel="stylesheet">
<style>
/* main colors, change them to restyle the planner */
:root {
    --ink: #514259;
    --paper: #fffdf8;
    --line: #e9dfea;
    --tint: #ffd1dc
}

* {
    box-sizing: border-box;
    margin: 0
}

body {
    --z: .85;
    zoom: var(--z);
    height: calc(100vh / var(--z));
    padding: calc(2vh / var(--z)) 2vw;
    font: 16px Nunito, sans-serif;
    color: var(--ink);
    background: repeating-linear-gradient(45deg, #d9b8c4 0 22px, #d4b0bd 22px 44px)
}

/* the open notebook: two pages and the month tabs */
#book {
    height: calc(96vh / var(--z));
    display: grid;
    grid-template-columns: 1fr 1fr 64px;
    filter: drop-shadow(0 18px 20px #0004)
}

.page {
    background: var(--paper);
    overflow: auto;
    padding: 28px 44px;
    position: relative
}

#left {
    border-radius: 22px 0 0 22px;
    box-shadow: inset -30px 0 30px -25px #0003
}

#right {
    box-shadow: inset 30px 0 30px -25px #0003;
    border-left: 14px dotted #a894ad
}

#tabs {
    display: flex;
    flex-direction: column;
    padding: 20px 0
}

#tabs button {
    flex: 1;
    border: 0;
    border-radius: 0 12px 12px 0;
    margin-bottom: 3px;
    width: 52px;
    font: 700 20px Caveat, cursive;
    color: var(--ink)
}

#tabs button.on {
    width: 64px
}

h1 {
    font: 700 clamp(40px, 5vw, 68px) Caveat, cursive
}

h2 {
    font: 700 30px Caveat, cursive;
    margin: 18px 0 6px
}

.tape {
    display: inline-block;
    background: var(--tint);
    padding: 0 28px;
    transform: rotate(-1.5deg);
    box-shadow: 0 2px 4px #0002
}

button {
    cursor: pointer;
    color: var(--ink);
    font: inherit
}

.weeks {
    display: grid;
    gap: 8px;
    margin-top: 8px
}

/* one row per week */
.week {
    display: grid;
    grid-template-columns: 70px repeat(7, 1fr);
    gap: 4px;
    align-items: center;
    padding: 4px;
    border-radius: 14px
}

.week.on {
    background: var(--tint)
}

.week button {
    border: 1px solid var(--line);
    background: #fff;
    border-radius: 10px;
    padding: 10px 0
}

.week button.name {
    border: 0;
    background: none;
    font: 700 21px Caveat, cursive
}

.week button.sel {
    background: var(--ink);
    color: #fff
}

.week button.full::after {
    content: " ♥";
    color: #e77fa8
}

.head {
    display: grid;
    grid-template-columns: 70px repeat(7, 1fr);
    gap: 4px;
    text-align: center;
    font-weight: 700;
    padding: 14px 4px 0
}

/* handwriting on lined paper */
textarea,
.task input[type=text] {
    width: 100%;
    border: 0;
    background: transparent;
    color: var(--ink);
    font: 700 22px/34px Caveat, cursive;
    outline-offset: 2px
}

textarea {
    resize: none;
    height: 136px;
    background: repeating-linear-gradient(transparent 0 33px, var(--line) 33px 34px);
    background-attachment: local
}

.task {
    display: flex;
    gap: 10px;
    align-items: center;
    border-bottom: 1px solid var(--line)
}

input[type=checkbox] {
    width: 19px;
    height: 19px;
    accent-color: #e77fa8;
    flex: none
}

.done {
    text-decoration: line-through;
    opacity: .55
}

.chips {
    display: flex;
    flex-wrap: wrap;
    gap: 8px
}

.chips button {
    border: 1px dashed #a894ad;
    background: none;
    border-radius: 20px;
    padding: 5px 14px
}

.chips button.on {
    background: var(--tint);
    border-style: solid
}

/* stack the pages on small screens */
@media(max-width:850px) {
    body {
        height: auto
    }

    #book {
        height: auto;
        grid-template-columns: 1fr 46px
    }

    .page {
        padding: 20px 12px;
        grid-column: 1
    }

    #tabs {
        grid-column: 2;
        grid-row: 1/3
    }

    #tabs button,
    #tabs button.on {
        width: 44px
    }
}
</style></head><body>
<main id="book">
 <section class="page" id="left">
  <h1 class="tape" id="month"></h1>
  <div class="head"><span></span><span>Mo</span><span>Tu</span><span>We</span><span>Th</span><span>Fr</span><span>Sa</span><span>Su</span></div>
  <div class="weeks" id="weeks"></div>
  <h2>Goals for this month</h2><textarea id="goals" aria-label="Goals for this month"></textarea>
 </section>
 <section class="page" id="right"></section>
 <nav id="tabs"></nav>
</main>
<script>
// one pastel color for each month, January first
const COLORS = ["#cfe3ff", "#ffd1dc", "#d5f0c8", "#e8d7ff", "#ffe3ec", "#fff0b8", "#c5efea", "#ffdcc2", "#e3d5f5", "#ffd3a8", "#e9d9cc", "#cde8d8"];
const MOODS = ["♥ lovely", "★ great", "✿ calm", "☾ sleepy", "☁ sad"],
  HABITS = ["Read", "Move", "Sleep early", "Gratitude"];
const $ = id => document.getElementById(id);
const now = new Date(),
  inYear = now.getFullYear() === 2027;
let data, month = inYear ? now.getMonth() : 0,
  week = null,
  day = null;

const iso = d => `2027-${String(month+1).padStart(2,"0")}-${String(d).padStart(2,"0")}`;

function el(tag, props = {}, ...kids) {
  const e = Object.assign(document.createElement(tag), props);
  e.append(...kids);
  return e
}

// saves quietly after every change
function save() {
  fetch("/data", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(data),
      keepalive: true
    })
    .catch(() => document.title = "Not saved! Is Python running?")
}

// splits the month into weeks starting on Monday (0 = empty box)
function weeksOfMonth() {
  const start = (new Date(2027, month, 1).getDay() + 6) % 7,
    last = new Date(2027, month + 1, 0).getDate();
  const cells = [...Array(start).fill(0), ...Array.from({
    length: last
  }, (_, i) => i + 1)];
  while (cells.length % 7) cells.push(0);
  return Array.from({
    length: cells.length / 7
  }, (_, i) => cells.slice(i * 7, i * 7 + 7));
}

// left page: month title, weeks and goals
function drawLeft() {
  document.documentElement.style.setProperty("--tint", COLORS[month]);
  const name = new Date(2027, month).toLocaleString("en", {
    month: "long"
  });
  $("month").textContent = name + " 2027";
  $("weeks").replaceChildren(...weeksOfMonth().map((days, w) => el("div", {
      className: "week" + (w === week ? " on" : "")
    },
    el("button", {
      className: "name",
      textContent: "Week " + (w + 1),
      onclick: () => {
        week = w;
        day = null;
        draw()
      }
    }),
    ...days.map(d => d ? el("button", {
      textContent: d,
      className: (d === day ? "sel " : "") + (data.days[iso(d)] ? "full" : ""),
      onclick: () => {
        week = w;
        day = d;
        draw()
      }
    }) : el("span")))));
  $("goals").value = data.goals[month + 1] || "";
  [...$("tabs").children].forEach((b, i) => b.className = i === month ? "on" : "");
}

// right page: the day you picked
function drawRight() {
  const right = $("right");
  if (!day) {
    right.replaceChildren(el("h1", {
        textContent: week === null ? "Hello, 2027 ✿" : "Week " + (week + 1)
      }),
      el("h2", {
        textContent: week === null ? "Pick a month on the side tabs, then a week." : "Now pick a day in this week."
      }));
    return;
  }
  const key = iso(day),
    page = data.days[key] || {};
  page.todos = page.todos || [];
  page.habits = page.habits || [];
  while (page.todos.length < 6) page.todos.push([false, ""]);
  const keep = () => {
    data.days[key] = page;
    save();
    drawLeft()
  };
  const tasks = page.todos.map((t, i) => {
    const text = el("input", {
      type: "text",
      value: t[1],
      className: t[0] ? "done" : "",
      ariaLabel: "Task " + (i + 1)
    });
    const box = el("input", {
      type: "checkbox",
      checked: t[0],
      ariaLabel: "Finished"
    });
    text.oninput = () => {
      t[1] = text.value;
      keep()
    };
    box.onchange = () => {
      t[0] = box.checked;
      text.className = box.checked ? "done" : "";
      keep()
    };
    return el("div", {
      className: "task"
    }, box, text);
  });
  const chips = (list, isOn, click) => el("div", {
    className: "chips"
  }, ...list.map(x => el("button", {
    textContent: x,
    className: isOn(x) ? "on" : "",
    onclick: () => {
      click(x);
      keep();
      drawRight()
    }
  })));
  const notes = el("textarea", {
    value: page.notes || "",
    ariaLabel: "Notes"
  });
  notes.oninput = () => {
    page.notes = notes.value;
    keep()
  };
  right.replaceChildren(
    el("h1", {
      className: "tape",
      textContent: new Date(2027, month, day).toLocaleDateString("en", {
        weekday: "long",
        day: "numeric",
        month: "short"
      })
    }),
    el("h2", {
      textContent: "To-do list"
    }), ...tasks,
    el("button", {
      textContent: "+ add a task",
      onclick: () => {
        page.todos.push([false, ""]);
        keep();
        drawRight()
      }
    }),
    el("h2", {
      textContent: "Mood"
    }), chips(MOODS, m => page.mood === m, m => page.mood = m),
    el("h2", {
      textContent: "Habits"
    }), chips(HABITS, h => page.habits.includes(h),
      h => page.habits = page.habits.includes(h) ? page.habits.filter(x => x !== h) : [...page.habits, h]),
    el("h2", {
      textContent: "Water"
    }), chips([1, 2, 3, 4, 5, 6, 7, 8], n => n <= (page.water || 0), n => page.water = page.water === n ? n - 1 : n),
    el("h2", {
      textContent: "Notes"
    }), notes);
}

function draw() {
  drawLeft();
  drawRight()
}

// build the month tabs on the side
$("tabs").append(...COLORS.map((c, i) => {
  const b = el("button", {
    textContent: new Date(2027, i).toLocaleString("en", {
      month: "short"
    }),
    onclick: () => {
      month = i;
      week = day = null;
      draw()
    }
  });
  b.style.background = c;
  return b
}));
$("goals").oninput = e => {
  data.goals[month + 1] = e.target.value;
  save()
};
// load what was saved, then show the planner
fetch("/data").then(r => r.json()).then(d => {
  data = d;
  data.days = data.days || {};
  data.goals = data.goals || {};
  draw()
});
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))

    def do_GET(self):
        if self.headers.get("Host") != ADDRESS:
            self.send_error(403)
        elif self.path == "/data":
            saved = SAVE_FILE.read_text(encoding="utf-8") if SAVE_FILE.exists() else "{}"
            self.reply(saved, "application/json")
        else:
            self.reply(PAGE, "text/html")

    def do_POST(self):
        # only our own page is allowed to save
        if (self.headers.get("Host") != ADDRESS
                or self.headers.get("Content-Type") != "application/json"):
            return self.send_error(403)
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        SAVE_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        self.reply("{}", "application/json")

    def log_message(self, *args):
        pass  # no need to print every request


if __name__ == "__main__":
    host, port = ADDRESS.split(":")
    server = HTTPServer((host, int(port)), Handler)
    print(f"Planner open at http://{ADDRESS}  (press Ctrl+C to stop)")
    webbrowser.open(f"http://{ADDRESS}")
    server.serve_forever()