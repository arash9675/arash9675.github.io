import json
"""Builds the portfolio's HTML pages from the data below.

Run:  python3 build.py
Writes index.html and projects/<slug>.html next to this file. No dependencies.

To add media later:
  * screenshots: put the file in assets/img/<slug>/ and add it to that project's "shots" list
  * trailer: set "youtube" to the video id (the part after watch?v=) or "video" to a file path
Anything marked TODO in the text is a fact still to confirm before publishing.
"""
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent

PERSON = {
    "name": "Arash Astanboos",
    "title": "Data analysis, automation and secure human–AI systems",
    "location": "Bonn, Germany",
    "email": "arash.astan@uni-bonn.de",
    "linkedin": "https://linkedin.com/in/arash-astanboos",
    "github": "https://github.com/arash9675",
    "photo": "assets/img/arash.webp",
    "name_fa": "",  # name in Persian script, shown small under the photo once Arash confirms the spelling
    "cv_pdf": "",  # e.g. "assets/Arash_Astanboos_CV.pdf" (the CV page only, without phone number)
}

# ---------------------------------------------------------------- projects
# Order here is the order on the home page. "tags" drive the filter buttons.
PROJECTS = [
    {
        "slug": "diplomatic-chess",
        "start": "2026-12",
        "title": "Diplomatic Chess",
        "kicker": "Game design · Rules design · Browser game",
        "tags": "games",
        "year": "2026",
        "summary": "Chess plus one piece. Every rule of normal chess stays the same; the only twist is the Diplomat, "
                   "which can never capture or be captured and simply blocks the square it stands on. "
                   "A tiny change with new interactions: endgames that are draws in normal chess can now be won.",
        "cover": "assets/img/chess2/cover.png",
        "facts": [("Type", "Personal project"), ("Twist", "Chess + 1 piece"), ("New piece", "Diplomat (D)"),
                  ("Play", "Computer or pass and play")],
        "stack": ["Game design", "Rules design", "Playtesting", "HTML", "CSS", "JavaScript", "Chess AI (minimax with alpha-beta pruning)"],
        "role": "I designed the variant and its rules. The playable browser version was built with Claude, an AI assistant.",
        "embed": "assets/games/chess2.html",
        "hero_loop": True,
        "body": """
<h2>Why a diplomat</h2>
<p>In normal chess many endgames are dead draws even when one side is clearly ahead. King and knight against a lone
king is the classic one: the knight cannot take away every square the king can escape to. Today even wars are often
settled through diplomacy and negotiation, so I wanted to update chess the same way: a piece that can win you a game
that is otherwise impossible to win, without shedding any blood. The Diplomat never takes anything. It just moves to an
empty square and stands there, and no other piece can move onto that square, so the king cannot run to it either.
A position that is a draw in normal chess can still have a solution: king and knight can never mate a lone king in
normal chess, but with the Diplomat and a diplomatic approach they can.</p>
<h2>The rules</h2>
<p>All the rules of normal chess stay exactly as they are. The twist is one extra piece per side and the new
interactions it brings:</p>
<ul>
  <li>Standard chess, plus one Diplomat per side: White's starts on a4, Black's on a5.</li>
  <li>It moves like a queen, but only to empty squares.</li>
  <li>It has diplomatic immunity: it never captures, can never be captured, gives no check and attacks nothing.</li>
  <li>It blocks lines for both sides, including castling when it stands between king and rook.</li>
  <li>After it moves it rests for one of your turns. A Diplomat move uses your whole turn, which can get you out of zugzwang.</li>
  <li>Everything else, from en passant to threefold repetition, works as in normal chess. In notation it is D, for example Df6.</li>
</ul>
<h2>Mating patterns</h2>
<p>Three positions that show what the Diplomat changes. Each was checked with the game's own move generator.</p>
<div class="game-embed doc"><iframe src="../assets/games/chess2-mates.html" title="Diplomatic Chess mating patterns" loading="lazy"></iframe></div>
<h2>Play it</h2>
""",
        "shots_title": "Screenshots",
        "shots": [],
    },
    {
        "slug": "gras-dashboard",
        "start": "2026-10",
        "title": "Forest-map comparison dashboard",
        "kicker": "Geospatial data · Dashboard · LLM assistant",
        "tags": "data ai",
        "featured": True,
        "year": "10/2026",
        "summary": "Compares two global 2020 forest maps (JRC GFC2020 and ForTy) inside 198 verified deforestation "
                   "polygons in Uganda and south-east Brazil: did each map show the trees that were later cleared?",
        "cover": "assets/img/gras/overview.webp",
        "facts": [("Type", "Individual project"), ("Context", "Job-application assignment"),
                  ("Stack", "PostGIS · Earth Engine · Streamlit"), ("Quality", "27 tests · CI")],
        "stack": ["Python", "PostgreSQL / PostGIS", "Google Earth Engine", "Streamlit", "MapLibre GL", "Plotly",
                  "Gemini API", "AI coding assistants", "Docker Compose", "GitHub Actions", "pytest"],
        "repo": "https://github.com/arash9675/gras-dashboard",
        "role": "Individual project. I scoped the question, designed the analysis, the data model and every page, and "
                "built the Earth Engine to PostGIS pipeline and the dashboard with AI coding assistants, then reviewed, "
                "tested and shipped it with Docker, 27 tests and CI.",
        "body": """
<h2>The question</h2>
<p>Every one of the 198 hand-drawn polygons was tree-covered before 2020 and cleared afterwards. A good 2020 baseline
for deforestation monitoring should therefore show trees there. The dashboard measures what each dataset says inside
those polygons, where the two disagree, and what each one can safely be used for.</p>
<h2>What it found</h2>
<ul>
  <li>ForTy marks <b>89.8%</b> of the polygon area as tree cover, GFC2020 only <b>37.5%</b>.</li>
  <li>The gap is widest in Uganda, where GFC2020 maps about 19% as forest.</li>
  <li>Most of the gap is a conflict over natural forest, not a difference in definitions: GFC2020 deliberately leaves
      tree crops and agroforestry out, which explains only a small part.</li>
  <li>The polygons are positive-only evidence, so the analysis reports omission (a lower bound) and agreement,
      never accuracy.</li>
</ul>
<h2>How it is built</h2>
<ul>
  <li><b>Pipeline:</b> GeoJSON upload → PostGIS → one Earth Engine extraction per polygon set, stored as an
      area-weighted pixel histogram per polygon on the 10 m grid.</li>
  <li><b>Analysis:</b> 95% bootstrap intervals per region, pixel cross-tabs, k-means location clusters (k chosen by
      silhouette), eleven named SQL insight queries.</li>
  <li><b>Assistant:</b> an optional Gemini page answers questions only from those queries and metrics, shows the SQL
      and rows behind every answer, and checks its numbers against them. Groq is the fallback when Gemini is busy.</li>
  <li><b>Delivery:</b> Docker Compose starts everything from a clean checkout. GitHub Actions runs lint, the tests
      against a throwaway PostGIS, and an image build on every push.</li>
</ul>
""",
        "shots_title": "Pages of the app",
        "shots": [
            ("assets/img/gras/start.webp", "Choose data", "Pick the reference polygons or upload your own GeoJSON; cached results open instantly."),
            ("assets/img/gras/overview.webp", "Overview", "Headline numbers per region with 95% bootstrap intervals, and ForTy's class mix."),
            ("assets/img/gras/insights.webp", "Insights", "Eleven named SQL queries, each with its answer, chart, SQL and rows."),
            ("assets/img/gras/compare.webp", "Compare datasets", "Pixel cross-tab of the two maps, per-polygon scatter, size and year effects."),
            ("assets/img/gras/polygons.webp", "Polygon table", "Every number per polygon; sort, download CSV or open it on the map."),
            ("assets/img/gras/findings.webp", "Findings", "Findings and recommendations, recomputed for whichever polygon set is selected."),
            ("assets/img/gras/about.webp", "Datasets & method", "Definitions, class handling and how each number is computed."),
            (None, "Map", "Screenshot to add: the MapLibre map with the polygons coloured by forest share."),
            (None, "Ask Gemini", "Screenshot to add: an answer with its tools, SQL and number check."),
        ],
    },
    {
        "slug": "metaex-lab",
        "start": "2026-10",
        "title": "Automating systematic reviews with open-weight LLMs",
        "kicker": "LLM pipeline · Evaluation · Usable security",
        "tags": "ai data",
        "featured_second": True,
        "year": "10/2026 – 02/2027",
        "summary": "metaex, a pipeline that reads usable-security papers and records how each study was done (design, "
                   "methods, sample and every hypothesis test), so systematic reviews that took months of hand coding "
                   "take minutes per paper.",
        "cover": "assets/img/metaex/results.svg",
        "badge": "Ongoing",
        "facts": [("Context", "Usable Security Lab (BeSec), University of Bonn"), ("Role", "Research assistant"),
                  ("Best open-weight", "93% closed · kappa 0.77"), ("Gold", "54 papers, 467 tests")],
        "stack": ["Python", "Ollama", "Qwen", "Nemotron", "Decision models: JEV, Nimble, pplx, kev", "GPT (comparison)", "JSON Schema", "OpenAlex"],
        "repo": None,
        "role": "Research assistant at the Usable Security Lab (BeSec), University of Bonn. I built the extraction "
                "pipeline, the benchmark and the corpus pipeline, and ran the model comparisons.",
        "body": """
<h2>The problem</h2>
<p>Science depends on systematic reviews and meta-analyses: studies that read hundreds of papers and record how each one
was done, from methods and participants to statistical tests and results. Today researchers do this coding by hand. It
takes months, so reviews are rare and go out of date quickly. In usable security alone, the top five venues published
over 10,000 papers between 2022 and 2026.</p>

<h2>What I built</h2>
<ul>
  <li><b>metaex</b>, a Python pipeline that reads a full paper and fills a structured schema based on Ortloff et al.
      (SOUPS 2023). It records study design, data-collection methods, sample, and every hypothesis test with its
      statistic, N and p-value.</li>
  <li>A <b>benchmark</b> that scores 8+ set-ups against Ortloff's expert annotations of 54 papers and 467 tests. The
      set-ups cover open-weight LLMs (Qwen, Nemotron), decision models (JEV, Nimble, pplx, kev), hybrids and GPT. It
      reports accuracy, Cohen's kappa, test-level F1, speed and cost.</li>
  <li><b>Hybrid and routing designs.</b> Fast decision models answer the closed questions, and an LLM extracts the open
      fields and the tests. All of it runs on the lab's own server, so papers never leave the university.</li>
  <li>A <b>corpus pipeline</b> that counted and filtered the five venues (about 1,075 suitable papers) and collected
      the PDFs.</li>
</ul>


<h2>Two kinds of model, four ways to combine them</h2>
<ul>
  <li><b>Decision models:</b> four run locally, and Jev, TypeSafe's hosted decision model, runs on the same interface for
      $0.042 per million input tokens. They never write text. Each gets the paper and a set of typed questions and returns a
      probability per option, so every answer comes with a confidence. Requests are capped at 64 KiB, so long papers lose
      their reference list and are split on paragraph boundaries, each part repeating title and abstract. Open fields
      become choices among candidate strings found in the paper, and every p-value passage is classified by test family.
      The numbers are parsed from the text, so a decision model cannot invent a value.</li>
  <li><b>Generative LLMs:</b> one request with the whole paper and the form, answer forced into a JSON schema
      (temperature 0, seed 42, 64k context), retried once if it breaks a rule.</li>
  <li><b>Hybrids:</b> the decision model answers the closed fields, the LLM the open fields and the tests. The routed
      hybrid sends a closed field to the LLM only where the LLM scored more than 0.02 higher on the 20-paper run.</li>
</ul>
<div class="table-wrap"><table>
  <thead><tr><th>Model</th><th>Role</th><th>Size</th><th>Quantization</th><th>Context used</th></tr></thead>
  <tbody>
    <tr><td>qwen3.8:27b</td><td>LLM</td><td>27.3B dense</td><td>Q8_0</td><td>64k</td></tr>
    <tr><td>nemotron-3.5-lightning:30b</td><td>LLM</td><td>32.9B MoE, 3B active</td><td>Q8_0</td><td>64k</td></tr>
    <tr><td>pplx-decider:27b</td><td>Decision</td><td>26.1B</td><td>MXFP8</td><td>32k</td></tr>
    <tr><td>kev:27b</td><td>Decision</td><td>25.6B</td><td>BF16</td><td>72k</td></tr>
    <tr><td>nimble-v3</td><td>Decision</td><td>9.0B</td><td>MXFP8</td><td>32k</td></tr>
    <tr><td>kev:4b</td><td>Decision</td><td>4.2B</td><td>Q8_0</td><td>72k</td></tr>
    <tr><td>jev-latest</td><td>Decision (hosted)</td><td>not published</td><td></td><td></td></tr>
    <tr><td>d3:9b</td><td>Decision</td><td>8.4B</td><td>MXFP8</td><td>256k (dropped: 4–12× slower)</td></tr>
  </tbody>
</table></div>
<p>The local models run on the lab's Mac Studio (M3 Ultra, 512 GB unified memory) under Ollama, one request at a time.
Two more decision models were excluded because their 4k and 16k windows could not hold a whole paper, and the 120B-class
LLMs were left out to keep run times manageable.</p>

<h2>Results</h2>
<ul>
  <li><b>93% agreement with expert coders</b> on closed fields (kappa 0.77) for the best open-weight hybrid. That is on
      par with GPT (92%), at almost no running cost.</li>
  <li>Hypothesis tests extracted with an <b>F1 of about 0.70</b>, with p-values matching in over 90% of cases.</li>
  <li>About <b>1 to 3 minutes per paper</b> instead of hours of manual work.</li>
  <li>Error analysis showed that most remaining "errors" come from coding rules the original authors never wrote down,
      not from reading mistakes. Making those rules explicit raised some fields from 37% to 83% accuracy.</li>
</ul>


<h2>Progress: where we started, where we are, what comes next</h2>
<ol class="prog">
  <li><span class="prog-when">Starting point</span><b class="prog-num">hours</b>
    <p>Experts code every paper by hand. Ortloff et al.'s coding of 54 papers and 467 tests is the gold standard we measure against.</p></li>
  <li><span class="prog-when">First benchmark, 54 papers</span><b class="prog-num">90%</b>
    <p>Best fully local hybrid (nimble-v3 + Qwen): 90% agreement on closed fields, kappa 0.70, test F1 0.66, about 3 minutes per paper.</p></li>
  <li class="prog-now"><span class="prog-when">Now</span><b class="prog-num">93%</b>
    <p>Best open-weight hybrid: 93% agreement, kappa 0.77, on par with GPT (92%). Test F1 about 0.70, p-values matching in over 90%
    of cases, 1 to 3 minutes per paper. The gain came from clearer question wording and coding rules written out explicitly.</p></li>
  <li class="prog-next"><span class="prog-when">Next: the full corpus</span><b class="prog-num">≈1,075 papers</b>
    <p>All suitable papers from the five usable-security venues, 2022–2026. At 1 to 3 minutes per paper that is about
    <b>18 to 54 hours</b> of server time, roughly <b>1 to 2.5 days</b> on the lab server. Before that, a check on new, unseen
    papers, including psychology and medical journals.</p></li>
</ol>

<h2>What I learned</h2>
<p>How the questions are worded mattered more than which model answered them. A frontier model did not beat a
well-designed local pipeline. Careful evaluation also mattered: cross-validation and in-sample caveats kept the results
honest.</p>

<h2>Next steps</h2>
<ul>
  <li>Validate on new, unseen papers, including psychology and medical journals.</li>
  <li>Run the full five-venue corpus to build an open, searchable database of methods and results in usable security.</li>
  <li>Release the pipeline so other fields can automate their own reviews.</li>
</ul>
""",
        "shots_title": "Pipeline",
        "shots_two": False,
        "shots": [("assets/img/metaex/results.svg", "An earlier benchmark round", "Closed-field accuracy with 95% intervals on the 54 papers, from a round before the final results above.")],
    },
    {
        "slug": "unbound-games",
        "start": "2018-01",
        "title": "Games at Unbound Game Studio",
        "kicker": "Game development · Unity3D · Project lead",
        "tags": "games",
        "year": "2018 – 2019",
        "summary": "Programmer, level designer, QA and later project lead on the studio's mobile and VR games: "
                   "the platformer “The Tokhme-Morgh”, the brain-training game “Zero One” and the VR game “The Tooth Fairy”.",
        "cover": "assets/img/unbound/tokhme-morgh-mother-hen.webp",
        "facts": [("Studio", "Unbound Game Studio, Mashhad"), ("Role", "Junior Programmer → Project Lead"),
                  ("When", "01/2018 – 09/2019"), ("Engine", "Unity3D (C#)")],
        "stack": ["Unity3D", "C#", "Level design", "QA", "A/B testing", "Kanban", "Scrum"],
        "repo": None,
        "role": "Junior Programmer from 01/2018, Project Lead from 09/2018. On The Tokhme-Morgh I designed the tutorial "
                "levels and did QA; on Zero One I was a programmer; on The Tooth Fairy a junior QA tester. As project lead "
                "for several hyper-casual games I introduced Kanban and Scrum, ran A/B tests and used user metrics to "
                "prioritise fixes.",
        "video": "assets/video/tokhme-morgh-trailer.mp4",
        "video_poster": "assets/video/tokhme-morgh-poster.jpg",
        "body": """
<h2>The Tokhme-Morgh <span class="muted small">2018 · tutorial level designer &amp; QA</span></h2>
<p>An action platformer for Android, released on Google Play. An egg refuses to share its mother's fate and breaks out
on its own adventure. Levels are synchronised to the music and are deliberately hard, in the spirit of Super Meat
Boy. I designed the tutorial levels that teach the controls and tested the game. The trailer above is the studio's.</p>
<h2>Zero One <span class="muted small">2019 · junior programmer</span></h2>
<p>A serious hyper-casual game for Android that trains both halves of the brain at once: the player reacts to
colours and solves quick calculations at the same time. Developed by the team in Unity3D and published.</p>
<h2>The Tooth Fairy <span class="muted small">2018 · junior QA tester</span></h2>
<p>An interactive 3D VR game that shows a dental treatment with animations and fantasy characters.</p>
<div class="video"><video src="../assets/video/tooth-fairy.mp4" poster="../assets/video/tooth-fairy-poster.jpg" controls preload="none"></video></div>
<h2>Introducing Unbound Game Studio</h2>
<p>The studio's introduction film.</p>
<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/3Qhs7waHnWc" title="Introducing Unbound Game Studio" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen loading="lazy"></iframe></div>
<p class="small"><a href="https://youtu.be/3Qhs7waHnWc">Watch on YouTube</a></p>
<h2>Leading the hyper-casual team</h2>
<p>From 09/2018 I led several hyper-casual projects: I introduced Kanban and Scrum, ran A/B tests on game variants and
used user metrics to decide which fixes came first.</p>
""",
        "shots_title": "Screenshots",
        "shots": [
            ("assets/img/unbound/tokhme-morgh-farm.webp", "The Tokhme-Morgh", "Opening of the story on the farm."),
            ("assets/img/unbound/tokhme-morgh-egg-breaks-out.webp", "The Tokhme-Morgh", "The egg breaks out."),
            ("assets/img/unbound/tokhme-morgh-saw-level.webp", "The Tokhme-Morgh", "A level with saw blades and coins."),
            ("assets/img/unbound/tokhme-morgh-checkpoint.webp", "The Tokhme-Morgh", "Reaching a checkpoint."),
            ("assets/img/unbound/zero-one.webp", "Zero One", "Colours and calculations at the same time."),
            ("assets/img/unbound/tooth-fairy-cavity.webp", "The Tooth Fairy", "VR dental treatment with fantasy characters."),
        ],
    },
    {
        "slug": "traffic-forecasting",
        "start": "2025-06",
        "title": "Traffic speed forecasting with Graph Transformers",
        "kicker": "Machine learning · Graph neural networks",
        "tags": "data ai",
        "year": "Summer 2025",
        "summary": "University lab, team of 3 comparing 9 models. I built and evaluated the Graph Transformer and GPS "
                   "models that forecast road speeds 12 steps ahead.",
        "cover": "assets/img/traffic/gps-vs-gt.webp",
        "facts": [("Context", "Lab, University of Bonn"), ("Team", "3 people"), ("Data", "METR-LA · PEMS-Bay"),
                  ("Best RMSE", "3.77 mph (1 day)")],
        "stack": ["Python", "PyTorch", "PyTorch Geometric", "Graph Transformer", "GPS", "Jupyter"],
        "repo": "https://github.com/arash9675/traffic-speed-forecasting",
        "role": "My part: the Graph Transformer and GPS models in PyTorch Geometric, with random-walk positional "
                "encodings, their experiments over 4 graph structures and 3 time resolutions, and the ablation on "
                "positional encodings. Teammates built the classic GNNs, Graphormer and the adjacency matrices.",
        "body": """
<h2>The task</h2>
<p>Forecast traffic speed at every road sensor 12 steps ahead from the last 12 steps, on METR-LA (207 sensors) and
PEMS-Bay (325 sensors), at three resolutions: 5 minutes, 1 hour and 1 day. Lab “Data Science in Practice:
Spatio-Temporal Data Analytics”, University of Bonn.</p>
<h2>My results</h2>
<ul>
  <li>PEMS-Bay: best RMSE <b>4.65 mph</b> at 1 hour (KNN graph) and <b>3.77 mph</b> at 1 day, where lane information
      helped most (KNN+Lane).</li>
  <li>METR-LA at 5 minutes: best <b>9.34 mph</b> (GPS, KNN+Lane). GPS was slightly better than the Graph Transformer
      on METR-LA; on PEMS-Bay the two were nearly identical.</li>
</ul>
<p>Across the team's comparison, all learned models beat the historical-average baseline, by the widest margin at
short horizons.</p>
""",
        "shots_title": "Figures from the report",
        "shots": [
            ("assets/img/traffic/gps-vs-gt.webp", "GPS vs Graph Transformer", "Test RMSE on METR-LA per graph structure, at 5 min, 1 hour and 1 day."),
            ("assets/img/traffic/adjacency-comparison.webp", "Graph structures on PEMS-Bay", "All models compared across the four adjacency matrices (team figure)."),
        ],
        "shots_two": False,
    },
    {
        "slug": "n8n-automation",
        "start": "2026-01",
        "title": "Self-hosted AI automation with n8n",
        "kicker": "Automation · LLM · APIs",
        "tags": "ai automation",
        "year": "2026",
        "summary": "n8n workflows on my own server: a job-matching pipeline that fetches postings via API and has an LLM "
                   "score each one against my CV, plus a Telegram-triggered YouTube pipeline.",
        "cover": "assets/img/n8n/workflow.webp",
        "facts": [("Type", "Personal project"), ("Hosting", "VPS with Docker"), ("LLM", "Gemini API"),
                  ("Triggers", "Schedule · Telegram")],
        "stack": ["n8n", "JavaScript", "Gemini API", "Telegram Bot API", "YouTube Data API", "Docker"],
        "repo": "https://github.com/arash9675/n8n-nodes-automation",
        "role": "Personal project, designed, built and hosted by me.",
        "body": """
<h2>Job-matching pipeline</h2>
<ul>
  <li>Fetches job postings from a job-search REST API on a schedule.</li>
  <li>Filters and normalises them in custom JavaScript nodes.</li>
  <li>Has Gemini score each posting against my CV, with Wait and If nodes to handle LLM latency and bad responses.</li>
</ul>
<h2>YouTube content pipeline</h2>
<p>A Telegram bot starts the upload flow through the YouTube Data API and reports channel metrics back.</p>
""",
        "shots_title": "Workflow",
        "shots": [("assets/img/n8n/workflow.webp", "n8n editor", "Telegram-triggered and scheduled workflows.")],
    },
    {
        "slug": "termincheck",
        "start": "2026-08",
        "title": "TerminCheck",
        "kicker": "Automation · Web scraping",
        "tags": "automation",
        "year": "08/2026",
        "summary": "A Telegram bot that watches the Bonn immigration office's booking calendar and alerts the moment a "
                   "free appointment appears, with a screenshot.",
        "cover": "assets/img/termincheck/cover.svg",
        "facts": [("Type", "Personal project"), ("Stack", "Python · Playwright"), ("Alerts", "Telegram"),
                  ("Check interval", "20 s")],
        "stack": ["Python", "Playwright", "Headless Chromium", "Telegram Bot API"],
        "repo": "https://github.com/arash9675/TerminCheck",
        "role": "Personal project, written by me to solve my own appointment search.",
        "body": """
<h2>What it does</h2>
<ul>
  <li>Opens the booking flow in headless Chromium and navigates to the residence-permit service.</li>
  <li>Reads the rendered page and decides whether free slots exist.</li>
  <li>Sends a Telegram alert with a screenshot instantly, a heartbeat every 5 hours and a daily summary.</li>
  <li>De-duplicates alerts by page content, so the same slot is never reported twice.</li>
</ul>
""",
        "shots_title": "Screenshots",
        "shots": [(None, "Telegram alert", "An alert with the calendar screenshot.")],
    },
    {
        "slug": "ashianeh",
        "start": "2026-11",
        "title": "Ashianeh: a guide for Iranians in NRW",
        "kicker": "Data pipeline · NLP · Web design · Volunteer project",
        "tags": "data",
        "year": "11–12/2026",
        "summary": "A Persian, English and German guide for Iranian newcomers in North Rhine-Westphalia. Official answers sit next to "
                   "what people actually experienced, distilled from 69,844 messages in two community Telegram groups, with names "
                   "removed and every rule checked against an official source.",
        "cover": "assets/img/ashianeh/home.webp",
        "facts": [("Type", "Volunteer project"), ("Messages analysed", "69,844"), ("Experiences published", "75 of 2,755 candidates"),
                  ("Languages", "Persian, English, German"), ("Runs on", "My own server")],
        "stack": ["Python", "BeautifulSoup", "lxml", "Regular expressions", "HTML", "CSS", "JavaScript", "Playwright", "Node.js"],
        "live": "https://ashianeh.de",
        "role": "I started the project, exported the group chats, decided what may be published and run the site. The processing "
                "scripts and the website were built with Claude, an AI assistant, and I reviewed every published entry.",
        "body": """
<h2>The problem</h2>
<p>Iranians who move to North Rhine-Westphalia ask the same questions again and again: how to renew a residence permit,
whether a blocked account is still needed, where to find a flat, which doctor speaks Persian. The official answers are
spread over a dozen government sites, and the practical answers are buried in years of group chat. Ashianeh puts both
side by side, in Persian, English and German.</p>

<h2>From 69,844 messages to 75 experiences</h2>
<p>The experiences on the site come from two community Telegram groups, one in Bonn (43,290 messages, April 2019 to December 2026)
and one in Cologne (26,554 messages, October 2021 to December 2026). Telegram exports them in two different formats, JSON and
paginated HTML, so the first job was to bring both into one table.</p>
<ol>
  <li><b>Parse.</b> A Python script reads both exports (JSON directly, the 47 HTML pages with BeautifulSoup and lxml),
      follows reply links and keeps only text messages: 69,844 in total.</li>
  <li><b>Anonymise.</b> Each sender is reduced to their initials. Usernames, e-mail addresses, phone numbers, IBANs and
      Telegram links are masked before anything else happens.</li>
  <li><b>Tag topics.</b> Keyword lists in Persian, German and English (for example <i>اقامت</i>, <i>Aufenthalt</i>,
      <i>Sperrkonto</i>, <i>بلوکه</i>) assign each message to 13 topics, from residence permits to driving licences.</li>
  <li><b>Find first-hand experiences.</b> A score rewards first-person past tense (<i>رفتم</i>, <i>گرفتم</i>, "I applied"),
      waiting times and amounts, and penalises questions. Messages under 80 characters are dropped. 2,755 candidates remain,
      each with the question it answered.</li>
  <li><b>Read and summarise by hand.</b> I read the strongest candidates per topic, recent ones first, and wrote 75 short summaries
      in 12 categories, each shown with initials, date and city.</li>
</ol>
<div class="table-wrap"><table>
  <thead><tr><th>Topic</th><th>Candidate experiences</th></tr></thead>
  <tbody>
    <tr><td>Housing</td><td>760</td></tr><tr><td>University</td><td>574</td></tr><tr><td>Residence permits</td><td>572</td></tr>
    <tr><td>Health and insurance</td><td>524</td></tr><tr><td>Visas and family visits</td><td>421</td></tr><tr><td>Jobs</td><td>347</td></tr>
    <tr><td>Passport and embassy</td><td>301</td></tr><tr><td>Law and rights</td><td>300</td></tr><tr><td>Banking</td><td>220</td></tr>
    <tr><td>Blocked account</td><td>122</td></tr><tr><td>Driving licence</td><td>67</td></tr><tr><td>Anmeldung and offices</td><td>36</td></tr>
    <tr><td>Citizenship</td><td>33</td></tr>
  </tbody>
</table></div>
<p class="muted">A message can belong to more than one topic, so the rows add up to more than 2,755.</p>

<h2>Privacy</h2>
<ul>
  <li><b>Initials and date only.</b> No full names, usernames or profile pictures appear on the site.</li>
  <li><b>Summaries, not quotes.</b> Every experience is rewritten in my own words, so it cannot be searched back to the original message.</li>
  <li><b>Contact details removed</b> in the pipeline itself, before any message was read.</li>
  <li><b>Nothing sensitive about third parties.</b> Names of friends, family or private landlords mentioned inside messages were left out.</li>
  <li><b>The raw exports stay offline.</b> Only the 75 summaries and the directory are published.</li>
</ul>

<h2>Fact checking</h2>
<p>Experiences are personal, so they never stand alone: each topic opens with the official rule and a link to the source,
and the experiences follow. Before publishing, every rule and figure in the FAQ was checked against official or primary
sources (Make it in Germany, BAMF, the Federal Foreign Office, city websites) as of November 2026, including:</p>
<ul>
  <li>Blue Card salary thresholds for 2026 and the new ones from 1 January 2027</li>
  <li>the minimum wage and Minijob limit, and the amounts for the Opportunity Card and student blocked accounts</li>
  <li>the 140 full days / 280 half days that international students may work</li>
  <li>the end of the three-year fast track to citizenship in October 2025</li>
  <li>the closure of Iran's consulates in Germany in November 2024, which changed where passports are renewed</li>
</ul>
<p>Checking also caught mistakes in the members' messages: an older post quoted the student work limit as 120/240 days,
and another gave the yearly cap on health insurance co-payments as a fixed sum when it is a share of income. Both are shown
with a correction next to them.</p>

<h2>The directory</h2>
<p>Doctors, restaurants and shops come from the group chats too: I counted how often each name was recommended and in which
years. A doctor is listed only if members recommended them and nobody reported the practice closed; doctors
with mixed or negative comments were left out rather than rated, because the site is not a review platform. A restaurant a
member reported closed in 2021 was removed. The first version had 33 entries, 12 of them Persian-speaking doctors, each showing
how often and when members mentioned it.</p>

<h2>Keeping it current</h2>
<ul>
  <li>Every amount that changes each January is shown with the date it was checked.</li>
  <li>The pipeline can be re-run on a fresh export at any time to surface new experiences for review.</li>
</ul>

<h2>How the design changed</h2>
<ol>
  <li><b>First version (late November).</b> A Persian and English one-page guide: pomegranate red and turquoise, with a row of
      tiled arches framing Cologne, Bonn and Düsseldorf.</li>
  <li><b>Community first (early December).</b> Colours from the pink-tiled Nasir al-Molk mosque in Shiraz, the Persian title in
      Nastaliq script, and experiences drawn as chat bubbles, since that is where they came from.</li>
  <li><b>A real landing page.</b> Stacking every section on one long page felt cluttered, especially on a phone. The home page became a search bar,
      "start from your situation" shortcuts and five entry points; every section got its own page and link.</li>
  <li><b>Liquid glass.</b> Frosted, translucent surfaces and a floating tab bar on phones, in the style of iOS, with solid
      fallbacks for people who turn transparency off.</li>
  <li><b>Ashianeh.</b> The site was renamed, German was added, and it moved to its own domain on my server. Restaurants and doctors
      became sub-sections of the directory with their own pages, and an events section was added. The logo moved away from the
      arch towards ancient Iranian imagery.</li>
</ol>
<p>Every version was checked with Playwright screenshots at phone and desktop width, in light and dark mode, in both reading
directions (right to left for Persian, left to right for English and German).</p>

<h2>How it is built</h2>
<ul>
  <li><b>Data:</b> Python with BeautifulSoup, lxml and regular expressions; JSON Lines and CSV as the working formats.</li>
  <li><b>Site:</b> hand-written HTML, CSS and JavaScript with no framework, right-to-left and left-to-right layouts from one source,
      hash links for every section, and a checklist that remembers your progress in the browser.</li>
  <li><b>Type:</b> Vazirmatn for text and Noto Nastaliq Urdu for the Persian title.</li>
  <li><b>Hosting:</b> my own server.</li>
</ul>

<h2>Next</h2>
<p>A chatbot prototype is ready but parked: it searches the FAQ and the experiences with BM25 keyword search (with Persian spelling
normalised) and lets a small language model answer only from what it finds, or returns the prepared answer as is when no model is used.</p>
""",
        "shots_title": "Screenshots",
        "shots": [("assets/img/ashianeh/home.webp", "Home page", "The English home page of ashianeh.de.")],
    },
    {
        "slug": "tabu-wash",
        "start": "2026-07",
        "title": "Tabu Wash: laundry app for my dormitory",
        "kicker": "Web app · Android · Volunteer project",
        "tags": "automation",
        "year": "07–08/2026",
        "summary": "A web app with an Android wrapper that shows which washers and dryers in my dormitory are free, "
                   "times your cycle and alerts you when your laundry is done.",
        "cover": "assets/img/laundry/cover.webp",
        "facts": [("Type", "Volunteer project"), ("Users", "400–700 residents in 4 buildings"), ("Machines", "13 washers and dryers"),
                  ("Runs on", "My own server")],
        "stack": ["Python", "FastAPI", "Google Sheets API", "Web Push (VAPID)", "PWA", "Capacitor (Android)", "GitHub Actions", "nginx", "systemd"],
        "repo": "https://github.com/arash9675/laundry-project",
        "live": "https://laundry.qd.je",
        "role": "Built and run by me, in my free time, for the residents of my dormitory.",
        "body": """
<h2>The problem</h2>
<p>Our dormitory has four buildings, each with five to seven floors and 20 to 25 residents per floor: somewhere between
400 and 700 people sharing 13 washers and dryers. The machines are busy almost all the time. You could not see which were
free, so people carried their basket down for nothing, and finished laundry sat in machines because nobody knew the cycle was over.</p>
<p>Broken machines hurt most. When a washer stops on an error mid-cycle, nobody notices until its owner comes back and finds
the clothes still dirty. They have lost the whole cycle and have to queue again, and the next person often loads the
same faulty machine.</p>

<h2>What it does</h2>
<ul>
  <li><b>Live board:</b> pick your building and see every washer and dryer, free or in use, and when each one finishes.</li>
  <li><b>Start a machine:</b> choose the program, and the app runs the timer for everyone to see.</li>
  <li><b>Alarm when done:</b> web push notifications on phones and desktops, with countdown reminders before the end.</li>
  <li><b>Self-healing status:</b> when a cycle's time is up, the machine is released automatically, so the board stays right
      even when someone forgets.</li>
  <li><b>Report a problem:</b> residents can flag a broken machine; reports clear once the cycle time has passed, and are
      rate-limited per person.</li>
  <li><b>Android app:</b> a Capacitor wrapper, built as an APK by GitHub Actions. On Android it schedules native local
      notifications, because web push is unreliable in a backgrounded WebView.</li>
</ul>

<h2>How it is built</h2>
<ul>
  <li>A FastAPI backend with a Google Sheet as the database, so the machine list can be edited without code.</li>
  <li>An installable web app (PWA) with a service worker for notifications.</li>
  <li>Hosted on my own server behind nginx with HTTPS, as an always-on service that restarts by itself.</li>
</ul>
""",
        "shots_title": "Screenshots",
        "shots": [("assets/img/laundry/buildings.webp", "Choose your building", "Free and busy washers and dryers per building."),
                  ("assets/img/laundry/machine.webp", "One machine", "Pick a program, turn on the alarm and start the timer.")],
    },
    {
        "slug": "repolarity-studio",
        "start": "2020-01",
        "title": "Murder in Shelter at Repolarity Studio",
        "kicker": "Game studio · Co-founder · Game design",
        "tags": "games",
        "year": "2020 – 2022",
        "summary": "Co-founded a small studio and designed “Murder in Shelter”, a multiplayer 2D social-deduction game "
                   "inspired by Mafia (Werewolf), released on Cafe Bazaar.",
        "cover": "assets/img/repolarity/murder-in-shelter.webp",
        "facts": [("Studio", "Repolarity Studio"), ("Role", "Co-founder, Game Designer, Project Lead"),
                  ("When", "08/2020 – 08/2022"), ("Released on", "Cafe Bazaar")],
        "stack": ["Game design", "Multiplayer", "Scrum", "Jira", "Team lead"],
        "repo": None,
        "store": None,  # TODO Cafe Bazaar link
        "role": "Co-founder, Game Designer and Project Manager. I designed the game and kept development on track with "
                "Scrum in Jira through to release.",
        "body": """
<h2>The game</h2>
<p>Working title “Carnage in the Farm”. A multiplayer 2D game mixing mystery, thriller, role-playing and social deduction, inspired by the party game
Mafia (Werewolf). Players have to find the murderer among them before it is too late.</p>
<h2>How we built it</h2>
<p>I wrote the game design and led a small team with Scrum in Jira until the game was released on Cafe Bazaar,
Iran's main Android store.</p>
""",
        "shots_title": "Screenshots",
        "shots": [("assets/img/repolarity/murder-in-shelter.webp", "Key art", "Murder in Shelter title art."),
                  (None, "Gameplay", "A gameplay screenshot")],
    },
    {
        "slug": "skydive",
        "start": "2022-01",
        "title": "Skydiving VR simulator",
        "kicker": "VR · Unity",
        "tags": "games",
        "year": "2022",
        "summary": "A skydiving simulator for VR where the player has to land on a target, built in Unity with the "
                   "XR Interaction Toolkit. MVP.",
        "cover": "assets/img/skydive/land-on-target.webp",
        "facts": [("Role", "Game designer, programmer"), ("Engine", "Unity (C#)"), ("Platform", "VR"), ("Status", "MVP")],
        "stack": ["Unity", "C#", "XR Interaction Toolkit", "XR Device Simulator"],
        "repo": "https://github.com/arash9675/skydive",
        "role": "Game designer and programmer. Built and tested with Unity's XR Device Simulator.",
        "body": """
<h2>About</h2>
<p>The player jumps, steers in free fall with hand controllers and tries to land on the target. I designed and
programmed the MVP and tested it in Unity's XR Device Simulator.</p>
""",
        "shots_title": "Screenshots",
        "shots": [("assets/img/skydive/land-on-target.webp", "Land on the Target", "Steering with both hands in free fall.")],
    },
    {
        "slug": "poster-design",
        "start": "2019-01",
        "title": "Posters and event graphics",
        "kicker": "Graphic design · Photoshop",
        "tags": "design",
        "year": "2019 – 2020",
        "summary": "Posters, social media visuals and covers I designed for the university game society's game jam, "
                   "workshops and events.",
        "cover": "assets/img/design/gamejam-poster-orange.webp",
        "cover_pos": "center 30%",
        "facts": [("Tool", "Adobe Photoshop"), ("For", "FUM video game society"), ("Formats", "A3 poster · Instagram"),
                  ("Event", "Game jam, 140+ participants")],
        "stack": ["Photoshop", "Layout", "Typography (Persian & Latin)", "Social media visuals"],
        "repo": None,
        "role": "Designer. As head of the video game student society at Ferdowsi University of Mashhad, I designed the "
                "visuals for our own events.",
        "body": """
<h2>FUM Online Game Jam campaign</h2>
<p>The key visual shows one character in three stages, from rough sketch to flat drawing to finished 3D render: what
a team does to an idea in 48 hours. The tagline reads “48 hours + your creativity + a few cups of coffee = one great
video game”. I explored several colour versions, then adapted the final one for sponsors, Instagram and the finalist
announcement.</p>
<div class="note">The character is a well-known game enemy used as fan art for a non-commercial student event.</div>
""",
        "shots_title": "Gallery",
        "shots_cols": "three",
        "shots": [
            ("assets/img/design/gamejam-poster-final.webp", "Game jam poster", "Final version, 48-hour online game jam."),
            ("assets/img/design/gamejam-poster-orange.webp", "Game jam poster", "Colour exploration."),
            ("assets/img/design/gamejam-poster-dark.webp", "Game jam poster", "Early concept: sketch, flat, 3D side by side."),
            ("assets/img/design/gamejam-instagram.webp", "Instagram post", "Square version with all sponsor logos."),
            ("assets/img/design/gamejam-poster-sponsors.webp", "Sponsor version", "Poster with media partners."),
            ("assets/img/design/gamejam-finalists.webp", "Finalists board", "The games that reached the final round."),
            ("assets/img/design/game-design-workshop.webp", "Game design workshop", "Retro platformer style poster for a 4-hour workshop."),
            ("assets/img/design/unity-workshop.webp", "Unity3D workshop", "Poster for a beginner Unity course."),
            ("assets/img/design/microprocessor-exhibition.webp", "Microprocessor lab exhibition", "Poster for a course-project exhibition."),
            ("assets/img/design/gameavar-report-cover.webp", "Gameavar report cover", "Cover of the society's publication report."),
        ],
    },
]

# ---------------------------------------------------------------- experience
EXPERIENCE = [
    ("work", "Solo Game Developer (side project)", "Independent · Bonn", "2026 – present", [
        "Design and develop a mobile strategy game in Godot; build fast prototypes to test ideas before full development.",
    ], None),
    ("work", "Working Student, Service (20 h/week)", "Subway · Bonn", "06/2026 – 10/2026", [
        "Recorded and calculated daily sales, cash and stock reconciliation, end-of-day reports.",
    ], None),
    ("work", "Working Student, Business Intelligence & Data Analytics", "Toyota Kreditbank GmbH · Cologne",
     "02/2024 – 01/2026", [
         "Designed, built and maintained ETL transformations in SQL and Python; analysed operational and financial data in Snowflake and Informix.",
         "Developed more than 5 Power BI and Tableau dashboards that Finance and Operations used to monitor performance KPIs.",
         "Prepared and validated data for the monthly close and maintained reports.",
         "Validated the data migration of the European branches: contracts, vehicles, customers and their relationships across all affected tables.",
         "Documented data quality issues in Jira Service Management and resolved them with IT.",
     ], None),
    ("work", "Co-founder, Project Lead and Game Designer", "Repolarity Studio · Mashhad", "08/2020 – 08/2022", [
        "Led a small team with Scrum in Jira and released the game “Murder in Shelter” on Cafe Bazaar.",
    ], "projects/repolarity-studio.html"),
    ("work", "Junior Programmer, Project Lead from 09/2018", "Unbound Game Studio · Mashhad", "01/2018 – 09/2019", [
        "Developed mini-games in Unity3D (C#), including the published cognitive-training game “Zero-One”.",
        "As project lead for several hyper-casual games, introduced Kanban and Scrum, ran A/B tests and used user metrics to prioritise fixes.",
    ], "projects/unbound-games.html"),
    ("edu", "M.Sc. Computer Science", "University of Bonn", "10/2023 – expected 12/2027", [
        "Data science and machine learning: Foundations of Data Science, Principles of Data Mining, Spatio-Temporal Data Analytics, Biomedical Data Science and AI.",
        "Security: Secure Software Engineering, Side Channel Attacks, Security in Digital Supply Chains, Human Factors of Security and Privacy.",
    ], None),
    ("edu", "B.Sc. Software Engineering", "Ferdowsi University of Mashhad", "2017 – 2021", [
        "Software architecture, database systems and algorithms; projects on image classification with pretrained CNNs and a weighted TF-IDF recommender.",
    ], None),
    ("vol", "Network Mentor (voluntary)", "Student dormitory · Bonn", "09/2026 – present", [
        "Troubleshoot residents' Internet problems and set up the connection for new arrivals.",
    ], None),
    ("vol", "Head of the video game student society", "Ferdowsi University of Mashhad", "2020 – 2021", [
        "Organised a game jam with 140+ participants and designed the event posters.",
    ], "projects/poster-design.html"),
]

# Skills per job for the visible "Skills" line (keywords recruiters and screening tools look for).
# Only tools named in the bullets above or confirmed by Arash.
# The "Play the curve" mini game (assets/js/game.js) stays off the live site until Arash says publish.
GAME = False
GAME_TAG = '<script src="assets/js/game.js" defer></script>\n' if GAME else ""
GAME_BTN = '\n    <button class="play-btn" type="button" hidden>Play the curve</button>' if GAME else ""

# ---------------------------------------------------------------- story pictures
# One finished picture per chapter of "How I got into data". They scroll in and out with their chapter (no dots here).
# games/study/bi/globe are drawn in dots by assets/img/story/make_dots.py (same look as the dot field); scan.svg is hand-drawn.
def story_svg(name):
    return (ROOT / "assets" / "img" / "story" / f"{name}.svg").read_text(encoding="utf-8")

ART_NOW = ('<div class="sa-pair" data-pair="gras">' + story_svg("globe") + '<p class="sa-cap">Forest-map dashboard: Brazil and Uganda</p></div>'
           + '<div class="sa-pair" data-pair="metaex">' + story_svg("scan")
           + '<p class="sa-cap">Systematic reviews: paper after paper read and checked (example values)</p></div>')
ART_GAMES, ART_STUDY, ART_BI = story_svg("games"), story_svg("study"), story_svg("bi")

JOB_SKILLS = {
    "Solo Game Developer (side project)": ["Godot", "Game design", "Prototyping"],
    "Working Student, Service (20 h/week)": ["Sales reporting", "Cash and stock reconciliation"],
    "Working Student, Business Intelligence & Data Analytics": ["Data engineering", "SQL", "Python", "ETL / ELT", "Data warehousing", "Business intelligence", "Data analysis", "Snowflake", "Snowpark", "Informix",
        "Power BI", "Tableau", "KPI dashboards", "Data migration", "Data validation", "Data quality", "Jira Service Management"],
    "Co-founder, Project Lead and Game Designer": ["Game design", "Team lead", "Scrum", "Jira"],
    "Junior Programmer, Project Lead from 09/2018": ["Unity3D", "C#", "A/B testing", "User metrics", "Kanban", "Scrum"],
    "M.Sc. Computer Science": ["Data science", "Machine learning", "Data mining", "Spatio-temporal analytics", "Secure software engineering"],
    "B.Sc. Software Engineering": ["Software architecture", "Databases", "Algorithms", "CNNs", "TF-IDF"],
}

SKILLS = [
    ("Programming", ["Python (Pandas, NumPy, scikit-learn, PyTorch)", "SQL (advanced)", "C#", "Java", "JavaScript (n8n)", "MATLAB"]),
    ("BI & databases", ["Power BI", "Tableau", "Snowflake (Snowpark)", "Informix", "PostgreSQL / PostGIS", "Data modelling", "Excel"]),
    ("Data science & ML", ["Regression & classification", "Graph neural networks", "Time-series forecasting", "Cohen's kappa, calibration", "A/B testing"]),
    ("GenAI & automation", ["LLM agents with controlled tool use", "LLM evaluation (κ, LLM-as-judge)", "Self-hosted LLMs (Ollama)", "Gemini API", "Prompt engineering", "n8n", "Playwright"]),
    ("Geospatial", ["Google Earth Engine", "PostGIS", "GeoJSON", "Remote sensing (10 m forest maps)"]),
    ("Engineering & tools", ["Docker", "GitHub Actions (CI/CD)", "Git", "Jira, Confluence", "Scrum, Kanban", "Unity3D, Godot"]),
]

LANGUAGES = "Persian (native) · English (C1, IELTS 7.0) · German (working towards B1)"
CERTS = ["Data Visualisation in Tableau (Great Learning, 2026)", "Data Visualization with Power BI (Udemy, 2026)",
         "Data-Driven Decision Making & Cost-Benefit Analysis (Udemy, 2026)"]

# ---------------------------------------------------------------- templates
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:ital,wdth,wght@0,75..100,400..700;1,75..100,400..700&display=swap" rel="stylesheet">')

SUN = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
MENU = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'


def kick(s):
    """Kicker strings are stored with middle dots; show them as a plain comma list."""
    return escape(s.replace(" · ", ", "))


def head(title, desc, base):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%23111111'/%3E%3Crect x='6' y='22' width='20' height='4' fill='%23ff5a1f'/%3E%3C/svg%3E">
{FONTS}
<link rel="stylesheet" href="{base}assets/css/style.css">
<script src="{base}assets/js/main.js"></script>
<script src="{base}assets/js/signal.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap">
  <a class="brand" href="{base}index.html">{escape(PERSON['name'])}</a>
  <div class="header-right">
    <nav class="nav" aria-label="Main">
      <a href="{base}index.html#work">Projects</a>
      <a href="{base}index.html#story">My story</a>
      <a href="{base}index.html#cv">CV</a>
      <a href="{base}index.html#volunteering">Arash IRL</a>
      <a href="{base}index.html#contact">Contact</a>
    </nav>
    <button class="icon-btn" data-theme-toggle aria-label="Switch light or dark theme">{SUN}</button>
    <button class="icon-btn menu-btn" aria-label="Menu" aria-expanded="false">{MENU}</button>
  </div>
</div></header>
<div class="scroll-line" aria-hidden="true"></div>
<main id="main">
"""


def foot():
    return f"""</main>
<footer><div class="wrap">
  <span>© <span data-year>2026</span> {escape(PERSON['name'])}, {escape(PERSON['location'])}</span>
  <span><a href="{PERSON['github']}">GitHub</a> <a href="{PERSON['linkedin']}">LinkedIn</a></span>
  <p class="ai-note">Designed and built with help from Claude, an AI assistant. All projects, numbers and experience are my own, and you can check them through the linked code and documents.</p>
</div></footer>
<script data-goatcounter="https://arash9675.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</body>
</html>
"""


# Newest first; the featured project leads its year.
PROJECTS.sort(key=lambda p: (p["start"], bool(p.get("featured"))), reverse=True)
CASES = {
    "gras-dashboard": {
        "shape": "world",
        "num": '89.8% <small>vs</small> 37.5%',
        "num_note": "tree cover that two global maps see inside the same 198 polygons, all of them forest before 2020",
        "did": ["Earth Engine to PostGIS pipeline on a 10 m grid", "Bootstrap intervals and k-means clusters per region",
                "An LLM assistant that answers only from the data and checks its own numbers"],
    },
    "metaex-lab": {
        "shape": "review",
        "play": "Each dot is one answer: grey ones are accepted, orange ones go to a person. Hover to stir them, click to scatter them.",
        "num": '93%',
        "num_note": "agreement with expert coders on closed fields (kappa 0.77) for the best open-weight set-up, on par with GPT (92%) at almost no running cost",
        "did": ["8+ set-ups benchmarked against expert coding of 54 papers and 467 tests",
                "Hypothesis tests extracted with F1 of about 0.70, p-values matching in over 90% of cases",
                "1 to 3 minutes per paper instead of hours, on the lab's own server"],
    },
}

# Not shown at the moment (he found it too fast without context). Kept for a possible place on the GRAS page.
# Illustrative rows for the hero: messy cell text -> cleaned text. A row with clean=None is a duplicate that gets dropped.
DEMO_ROWS = [
    [("P-001", None), ("uganda ", "Uganda"), ("12,4 ha", "12.4 ha"), ("yes", "tree"), ("0", "no tree")],
    [("p_002", "P-002"), ("UG", "Uganda"), ("0.087 km²", "8.7 ha"), ("Y", "tree"), ("N", "no tree")],
    "drop",
    [("P-003", None), ("Brasil", "Brazil"), ("31ha", "31.0 ha"), ("1", "tree"), ("NULL", "no tree")],
    [("P-004 ", "P-004"), ("BR", "Brazil"), ("5.2", "5.2 ha"), ("TRUE", "tree"), ("true", "tree")],
]


def demo():
    rows = []
    for r in DEMO_ROWS:
        if r == "drop":
            rows.append('<tr class="dup" data-drop><td>p_002</td><td>UG</td><td>0.087 km²</td><td>Y</td><td>N</td></tr>')
            continue
        cells = "".join(f'<td data-clean="{escape(c)}">{escape(m)}</td>' if c else f"<td>{escape(m)}</td>" for m, c in r)
        rows.append(f"<tr>{cells}</tr>")
    return f"""<figure class="demo" data-demo aria-label="Animation: messy rows are cleaned and become a chart">
  <div class="demo-bar"><span class="demo-file">polygons_raw.csv</span><span class="demo-state" aria-hidden="true">raw</span>
    <button class="demo-replay" type="button">Replay</button></div>
  <div class="demo-stage">
    <table class="demo-table" aria-hidden="true">
      <thead><tr><th>polygon</th><th>country</th><th>area</th><th>ForTy</th><th>GFC2020</th></tr></thead>
      <tbody>{''.join(rows)}</tbody>
    </table>
    <div class="demo-chart">
      <p class="demo-q">Share of polygon area each map calls tree cover, all 198 polygons</p>
      <div class="bar" style="--v:89.8"><span>ForTy</span><i></i><b>89.8%</b></div>
      <div class="bar b2" style="--v:37.5"><span>GFC2020</span><i></i><b>37.5%</b></div>
      <p class="demo-a">Every polygon was forest before 2020. One of the two maps misses most of it.</p>
    </div>
  </div>
  <figcaption>The rows are an illustration. The chart is the real result of my <a href="projects/gras-dashboard.html">forest-map dashboard</a>.</figcaption>
</figure>"""


# Data science methods per project, shown with the tools in the "Skills" line. Only what each project page describes.
METHODS = {
    "metaex-lab": ["Data science", "NLP", "Information extraction", "LLM evaluation", "Benchmarking", "Gold-standard dataset",
                   "Data annotation / coding scheme", "Structured LLM output", "Local LLMs", "Model comparison",
                   "Cohen's kappa", "F1, precision, recall", "Accuracy metrics", "Cross-validation", "Error analysis",
                   "Hypothesis-test extraction", "Data pipeline", "PDF text processing", "Experiment design", "Meta-research"],
    "gras-dashboard": ["Data engineering", "ETL pipeline", "Geospatial analysis", "Remote sensing data", "Data cleaning",
                       "Data validation", "Statistics", "Bootstrap confidence intervals", "K-means clustering",
                       "Data visualization", "Dashboard design", "LLM assistant", "LLM grounding / fact checks",
                       "Testing", "CI/CD"],
    "traffic-forecasting": ["Machine learning", "Deep learning", "Graph neural networks", "Transformers",
                            "Time-series forecasting", "Spatio-temporal data", "Model evaluation (RMSE)",
                            "Ablation study", "Experiment design"],
    "n8n-automation": ["Workflow automation", "API integration", "Data pipeline", "Data normalisation", "LLM scoring",
                       "Error handling", "Self-hosting"],
    "termincheck": ["Web scraping", "Browser automation", "Monitoring and alerting", "Deduplication"],
    "unbound-games": ["A/B testing", "User metrics", "KPI analysis", "Data-driven product decisions"],
    "diplomatic-chess": ["Game AI", "Search algorithms"],
    "ashianeh": ["Data pipeline", "Data cleaning", "Anonymisation", "Text classification",
                 "Multilingual NLP (Persian, German, English)", "Fact checking", "Information architecture",
                 "Responsive and RTL web design", "Visual regression testing"],
}


def all_skills(p):
    seen, out = set(), []
    for x in METHODS.get(p["slug"], []) + p["stack"]:
        if x.lower() not in seen:
            seen.add(x.lower()); out.append(x)
    return out


def skills_line(items):
    return f'<p class="skills-used"><span>Skills</span> {escape(", ".join(items))}</p>' if items else ""


def case(p):
    c = CASES[p["slug"]]
    media = f'<img src="{p["cover"]}" alt="{escape(p["title"])}" loading="lazy">'
    did = "".join(f"<li>{escape(d)}</li>" for d in c["did"])
    status = f' <span class="case-status">{escape(p["badge"])}</span>' if p.get("badge") else ""
    play = c.get("play")  # the dot picture behind this case reacts to hover and click (signal.js)
    hint = f'\n    <p class="dots-hint">{escape(play)}</p>' if play else ""
    return f"""<article class="case" data-shape="{CASES[p['slug']]['shape']}"{' data-play' if play else ''}>
  <div class="case-text">
    <p class="case-meta">{escape(p['year'])}{status}</p>
    <h3><a href="projects/{p['slug']}.html">{escape(p['title'])}</a></h3>
    <p class="case-num">{c['num']}</p>
    <p class="case-note">{escape(c['num_note'])}</p>
    <ul class="case-did">{did}</ul>
    {skills_line(all_skills(p))}
    <a class="case-link" href="projects/{p['slug']}.html">Read the case</a>{hint}
  </div>
  <a class="case-media" href="projects/{p['slug']}.html" tabindex="-1" aria-hidden="true">{media}</a>
</article>"""


def index_row(p):
    img = f' data-img="{p["cover"]}"' if p.get("cover") else ""
    thumb = f'<img class="ix-thumb" src="{p["cover"]}" alt="" loading="lazy">' if p.get("cover") else ""
    return f"""<li><a class="ix-row" href="projects/{p['slug']}.html"{img}>
  <span class="ix-year">{escape(p['year'])}</span>
  <span class="ix-title">{escape(p['title'])}</span>
  <span class="ix-kind">{kick(p['kicker'])}</span>
  <span class="ix-skills">{escape(", ".join(all_skills(p)))}</span>{thumb}</a></li>"""


def index_page():
    cases = [p for p in PROJECTS if p["slug"] in CASES]
    cases.sort(key=lambda p: list(CASES).index(p["slug"]))
    rest = [p for p in PROJECTS if p["slug"] not in CASES]
    cv = []
    for kind, title, org, when, bullets, link in EXPERIENCE:
        if kind == "vol":
            continue
        lis = "".join(f"<li>{escape(b)}</li>" for b in bullets)
        more = f' <a href="{link}">See the project</a>' if link else ""
        cv.append(f"""<li class="cv-{kind}"><span class="cv-when">{escape(when)}</span>
  <details><summary><b>{escape(title)}</b><span>{escape(org.replace(' · ', ', '))}</span></summary>
  <ul>{lis}</ul>{more}</details>{skills_line(JOB_SKILLS.get(title, []))}</li>""")
    skills = "".join(f"<div><dt>{escape(h)}</dt><dd>{escape(', '.join(items))}</dd></div>" for h, items in SKILLS)
    photo = (f'<img class="photo" src="{PERSON["photo"]}" alt="{escape(PERSON["name"])}">' if PERSON["photo"] else "")
    fa = f'<span class="name-fa" lang="fa" dir="rtl">{escape(PERSON["name_fa"])}</span>' if PERSON.get("name_fa") else ""
    cv_btn = (f'<a class="btn btn-line" href="{PERSON["cv_pdf"]}">Download CV</a>' if PERSON["cv_pdf"] else "")
    return head(f"{PERSON['name']}, portfolio",
                "Data analysis, automation and secure human–AI systems. Arash Astanboos, M.Sc. Computer Science student in Bonn.",
                "") + f"""
<section class="hero" id="about" data-shape="noise"><div class="wrap">
  <div class="hero-grid">
    <div class="hero-copy">
      <h1 class="hero-name"><span>Arash</span> <span>Astanboos</span></h1>
      <p class="lead">I make messy data answer questions, and I make sure the answer can be checked, especially when an AI gave it.</p>
      <p class="intro">I study computer science in Bonn and spent two years in business intelligence at Toyota Kreditbank.
      Before that I made games, which is where I first watched a few numbers change a whole product.</p>
      <div class="hero-actions">
        <a class="btn btn-solid" href="#work">See the work</a>
        <a class="btn btn-line" href="mailto:{PERSON['email']}">Email me</a>
        {cv_btn}
      </div>
      <p class="hero-status">Looking for a working student role in data, AI or automation, in NRW or remote.</p>
    </div>
    <figure class="hero-id">{photo}{fa}<figcaption>{escape(PERSON['location'])}<br>M.Sc. Computer Science, expected 12/2027</figcaption></figure>
  </div>
</div></section>

<section class="story-sec" id="story" data-nodots><div class="wrap story-grid">
  <div class="story-head"><h2>How I got into data</h2>{GAME_BTN}</div>
  <ol class="story">
    <li><figure class="story-art">{ART_GAMES}</figure><span class="story-when">2018–22</span><div>
      <h3>Games taught me to read data</h3>
      <p>As project lead and game designer, I tracked our games in Google Analytics: cost per install, session length and
      the rest. We ran A/B tests, read player feedback and shipped small tweaks, and the tweaks brought in more players.</p>
      <div class="story-shots">
        <img src="assets/img/unbound/tokhme-morgh-farm.webp" alt="The Tokhme-Morgh, Unbound Game Studio" loading="lazy">
        <img src="assets/img/repolarity/murder-in-shelter.webp" alt="Murder in Shelter, Repolarity Studio" loading="lazy">
        <img src="assets/img/unbound/zero-one.webp" alt="Zero One, Unbound Game Studio" loading="lazy">
      </div></div></li>
    <li><figure class="story-art">{ART_STUDY}</figure><span class="story-when">2023–</span><div>
      <h3>A master's built around it</h3>
      <p>At the University of Bonn I followed that thread three ways.</p>
      <dl class="courses">
        <div><dt>Data analysis</dt><dd>Foundations of Data Science, Spatio-Temporal Data Analytics, Lab Data Science in Practice, Biomedical Data Science and AI, Seminar on Data Mining and Learning Algorithms</dd></div>
        <div><dt>Intelligent systems</dt><dd>Robot Learning, Seminar AI Ethics</dd></div>
        <div><dt>Security and human–AI interaction</dt><dd>Human Factors of Security and Privacy, Secure Software Engineering, Security in Digital Supply Chains, Side Channel Attacks</dd></div>
      </dl></div></li>
    <li><figure class="story-art">{ART_BI}</figure><span class="story-when">2024–26</span><div>
      <h3>Business intelligence at Toyota</h3>
      <p>As a working student at Toyota Kreditbank I built ETL in SQL and Python on Snowflake and Informix, made more than
      five Power BI and Tableau dashboards for Finance and Operations, and validated the data migration of the European branches.</p></div></li>
    <li class="story-now"><span class="story-when">Now</span><div>
      <h3>From skills to finished products</h3>
      <p>In my two latest projects I combined what each step taught me and took it all the way to something people can use.</p></div>
      <div class="now-cards">
        <article class="now-card sa-pair" data-pair="gras"><figure class="story-art">{story_svg("globe")}</figure>
        <h4><a href="projects/gras-dashboard.html" data-pair="gras">Forest-map comparison dashboard</a></h4>
        <p>The ETL and validation habits from Toyota built the pipeline from Earth Engine into PostGIS. Spatio-temporal analysis
        from my master's gave the statistics: bootstrap intervals and k-means clusters per region. The dashboard work turned it
        into one screen with an AI assistant that answers only from the data and checks its own numbers.</p></article>
        <article class="now-card sa-pair" data-pair="metaex"><figure class="story-art">{story_svg("scan")}</figure>
        <h4><a href="projects/metaex-lab.html" data-pair="metaex">Automating systematic reviews with open-weight LLMs</a></h4>
        <p>Data science courses shaped the benchmark: 8+ set-ups scored against expert coding of 54 papers and 467 tests.
        Security and human–AI work shaped the design: everything runs on the lab's own server, so papers never leave the
        university. Pipeline experience built the corpus pipeline that found about 1,075 suitable papers in five venues.</p></article>
      </div></li>
  </ol>
</div></section>

{GAME_TAG}<section class="work" id="work"><div class="wrap">
  <h2 class="work-h">Projects</h2>
{chr(10).join(case(p) for p in cases)}
  <h2 class="ix-h" id="projects">Everything else</h2>
  <div class="ix-wrap" data-shape="noise">
  <ul class="ix">
{chr(10).join(index_row(p) for p in rest)}
  </ul>
  <aside class="ix-preview" aria-hidden="true"><figure><img src="{rest[0]['cover']}" alt=""><figcaption>{escape(rest[0]['title'])}</figcaption></figure></aside>
  </div>
</div></section>

<section class="cv" id="cv" data-shape="noise"><div class="wrap cv-grid">
  <div>
    <h2>CV</h2>
    <p class="muted">Open a line for the details.</p>
  </div>
  <div>
    <ol class="cv-list">
{chr(10).join(cv)}
    </ol>
    <h3 class="cv-sub" id="skills">Skills</h3>
    <dl class="skill-lines">{skills}
      <div><dt>Languages</dt><dd>{escape(LANGUAGES.replace(' · ', ', '))}</dd></div>
      <div><dt>Certificates</dt><dd>{escape(', '.join(CERTS))}</dd></div>
    </dl>
  </div>
</div></section>

<section class="outside" id="volunteering" data-shape="noise"><div class="wrap outside-grid">
  <div>
    <h2>Arash IRL</h2>
    <p class="outside-intro">I like helping people solve their problems, and a lot of what I do outside work is voluntary.</p>
    <div class="outside-item">
      <a class="oi-img" href="projects/tabu-wash.html"><img src="assets/img/laundry/buildings.webp" alt="Tabu Wash on a phone: which machines are free in each building" loading="lazy" style="object-position:top"></a>
      <div class="oi-text">
      <h3>Network mentor in my student dormitory</h3>
      <p class="outside-org">Bonn, voluntary, since 09/2026</p>
      <p>When a resident's Internet stops working, I'm the person they knock on. I fix their connections and set up
      access for everyone who moves in, so new arrivals are online from their first day.</p>
      <p>Talking to residents, I kept hearing the same complaint about the laundry room: people carried their basket down to the
      basement only to find every machine busy, and a broken machine could sit unnoticed for days. As my first initiative in the role I launched
      <a href="projects/tabu-wash.html">Tabu Wash</a>, a web app with an Android wrapper. It shows which washers and dryers in our
      four buildings are free, rings when your cycle is done, and lets neighbours report a faulty machine. Residents make fewer
      wasted trips downstairs, and problems reach the people who can fix them.</p>
      <a href="projects/tabu-wash.html">See the app</a>
      </div>
    </div>
    <div class="outside-item">
      <a class="oi-img" href="https://ashianeh.de"><img src="assets/img/ashianeh/home.webp" alt="The ashianeh.de home page in English" loading="lazy" style="object-position:left top"></a>
      <div class="oi-text">
      <h3>Ashianeh, a guide for Iranians in North Rhine-Westphalia</h3>
      <p class="outside-org">Bonn, voluntary, 2026</p>
      <p>Newcomers from Iran keep asking the same questions about residence permits, jobs, housing and paperwork, and the
      answers are scattered across offices and group chats. I built <a href="https://ashianeh.de">ashianeh.de</a> to collect them
      in one place, in Persian, English and German: the official answer next to what Iranians in Bonn and Cologne actually
      experienced, plus offices, doctors and Iranian businesses across the region with their current status. I host and run it
      myself on my own server.</p>
      <a href="projects/ashianeh.html">How I built it</a>
      </div>
    </div>
    <div class="outside-item">
      <a class="oi-img" href="projects/poster-design.html"><img src="assets/img/design/gamejam-poster-final.webp" alt="FUM Online Game Jam poster that I designed" loading="lazy" style="object-position:center top"></a>
      <div class="oi-text">
      <h3>Head of the university's video game society</h3>
      <p class="outside-org">Ferdowsi University of Mashhad, 2020–2021</p>
      <p>I led the society's team and we ran the FUM Online Game Jam: 48 hours, more than 140 participants, finalists and sponsors.
      We also held Unity and game design workshops, and I designed every poster and social media visual myself, including this one.</p>
      <a href="projects/poster-design.html">See the posters</a>
      </div>
    </div>
  </div>
</div></section>

<section class="contact" id="contact"><div class="wrap">
  <h2>Need someone who can clean the data and question the answer?</h2>
  <p>I'm looking for a working student role in NRW or remote. Email is the fastest way to reach me.</p>
  <a class="contact-mail" href="mailto:{PERSON['email']}">{escape(PERSON['email'])}</a>
  <p class="contact-more"><a href="{PERSON['linkedin']}">LinkedIn</a> <a href="{PERSON['github']}">GitHub</a></p>
</div></section>
""" + foot()


# The dot field behind each project header forms a small piece of data from that project (see GEN in signal.js).
SHAPE = {"gras-dashboard": "globe", "metaex-lab": "review", "traffic-forecasting": "forecast",
         "n8n-automation": "funnel", "termincheck": "ticks", "unbound-games": "growth",
         "repolarity-studio": "suspect", "tabu-wash": "ticks", "diplomatic-chess": "board", "skydive": "descent", "poster-design": "crowd", "ashianeh": "crowd"}


def embed_html(p, base):
    if not p.get("embed"):
        return ""
    src = base + p["embed"]
    return (f'<div class="game-embed"><iframe src="{src}" title="{escape(p["title"])}, playable" loading="lazy"></iframe></div>'
            f'<p class="embed-open"><a href="{src}">Open the game full screen</a></p>'
            # same origin, so the frame grows to fit the game instead of scrolling inside the page
            '<script>(()=>{document.querySelectorAll(".game-embed iframe").forEach(f=>{const fit=()=>{try{const d=f.contentDocument;'
            'if(!d)return;d.documentElement.style.overflow="hidden";f.style.height=d.documentElement.scrollHeight+"px"}catch(e){}};'
            'f.addEventListener("load",()=>{fit();new ResizeObserver(fit).observe(f.contentDocument.body)});addEventListener("resize",fit)})})()</script>')


def project_page(i, p):
    base = "../"
    facts = "".join(f'<div><dt>{escape(k)}</dt><dd>{kick(v)}</dd></div>' for k, v in p["facts"])
    tools = "".join(f'<li>{escape(s)}</li>' for s in p["stack"])
    video = ""
    if p.get("youtube"):
        video = (f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{p["youtube"]}" '
                 f'title="{escape(p["title"])} trailer" allowfullscreen loading="lazy"></iframe></div>')
    elif p.get("video"):
        vp = f' poster="{base}{p["video_poster"]}"' if p.get("video_poster") else ""
        video = f'<div class="video"><video src="{base}{p["video"]}"{vp} controls preload="metadata"></video></div>'
    shots = ""
    real_shots = [x for x in p["shots"] if x[0]]  # media still to come is left out of the public build
    if real_shots:
        figs = []
        for src, title, cap in real_shots:
            inner = f'<button aria-label="Enlarge: {escape(title)}"><img src="{base}{src}" alt="{escape(title)}: {escape(cap)}" loading="lazy"></button>'
            figs.append(f'<figure class="shot">{inner}<figcaption><b>{escape(title)}.</b> {escape(cap)}</figcaption></figure>')
        cols = p.get("shots_cols", "two" if p.get("shots_two", True) else "")
        shots = f'<h2>{escape(p["shots_title"])}</h2><div class="gallery {cols}">{"".join(figs)}</div>'
    links = ""
    if p.get("repo"):
        links += f'<a class="btn btn-solid" href="{p["repo"]}">View code on GitHub</a>'
        links += f'<p class="repo-url">{escape(p["repo"].replace("https://", ""))}</p>'
    if p.get("live"):
        links += f'<a class="btn btn-line" href="{p["live"]}">Open the app</a>'
    if p.get("store"):
        links += f'<a class="btn btn-line" href="{p["store"]}">Store page</a>'
    if not links:
        links = '<p class="muted">No public repository.</p>'
    prev_p, next_p = PROJECTS[i - 1], PROJECTS[(i + 1) % len(PROJECTS)]
    return head(f"{p['title']}, {PERSON['name']}", p["summary"], base) + f"""
<div class="wrap">
  <p class="crumbs"><a href="{base}index.html#work">All projects</a></p>
  <section class="p-hero{' has-loop' if p.get('hero_loop') else ''}" data-shape="{SHAPE.get(p['slug'], 'histogram')}" data-top>
    {'<figure class="mate-loop" data-mate-loop role="img"></figure><script src="../assets/js/mate-loop.js" defer></script>' if p.get('hero_loop') else ''}
    <p class="p-meta"><span class="p-year">{escape(p['year'])}</span> {kick(p['kicker'])}</p>
    <h1>{escape(p['title'])}</h1>
    <p class="lead">{escape(p['summary'])}</p>
    <dl class="facts">{facts}</dl>
    {skills_line(all_skills(p))}
  </section>
  {video}
  <div class="p-layout">
    <article class="p-main">
      {p['body']}
      {embed_html(p, base)}
      {shots}
    </article>
    <aside class="p-side">
      <div class="role"><h3>My role</h3><p>{escape(p['role'])}</p></div>
      <div><h3>Tools</h3><ul class="tool-list">{tools}</ul></div>
      <div><h3>Links</h3>{links}</div>
    </aside>
  </div>
  <nav class="next-prev" aria-label="More projects">
    <a href="{prev_p['slug']}.html"><small>Newer</small>{escape(prev_p['title'])}</a>
    <a href="{next_p['slug']}.html"><small>Older</small>{escape(next_p['title'])}</a>
  </nav>
</div>
""" + foot()


if __name__ == "__main__":
    (ROOT / "projects").mkdir(exist_ok=True)
    # schema.org Person: lets search engines and job tools read the skills as data
    ld = {"@context": "https://schema.org", "@type": "Person", "name": PERSON["name"], "url": "https://arash9675.github.io",
          "jobTitle": "M.Sc. Computer Science student", "sameAs": [PERSON["linkedin"], PERSON["github"]],
          "knowsAbout": sorted({x for _, items in SKILLS for x in items} | {x for v in JOB_SKILLS.values() for x in v} | {x for v in METHODS.values() for x in v})}
    ld_tag = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n</head>'
    (ROOT / "index.html").write_text(index_page().replace("</head>", ld_tag, 1), encoding="utf-8")
    for i, p in enumerate(PROJECTS):
        (ROOT / "projects" / f"{p['slug']}.html").write_text(project_page(i, p), encoding="utf-8")
    print(f"built index.html and {len(PROJECTS)} project pages")
