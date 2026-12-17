# WriteQuest — English Writing Adventures

A mobile-first companion to ReadQuest. Plain HTML, CSS, JavaScript with an optional local Python 3 + SQLite backend. No npm, pip, AI service, API key or paid dependency required.

## Publish on GitHub Pages tonight

1. Extract the ZIP and open the **WriteQuest** folder.
2. Go to https://github.com/new and create a repository named `writequest`.
3. Upload the **contents of the WriteQuest folder**, not the surrounding folder. Use **Add file → Upload files**, then **Commit changes**.
4. Go to **Settings → Pages**. Under Build and deployment select **Deploy from a branch**, choose **main**, select **/ (root)**, and save.
5. Wait for deployment. GitHub provides the address, typically `https://YOUR-USERNAME.github.io/writequest/`.
6. Open the published URL on your phone. Try a drill, submit a writing response, export it, import it in a separate browser, and grade it.

GitHub Pages hosts static HTML, CSS and JavaScript but does **not** execute Python server code. All learner and browser-based teacher features work on Pages without Python.

Official GitHub guide: https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site

## Use on your computer

Open `index.html` locally, or run the optional Python server:

```bash
cd WriteQuest
python server.py
```

Open http://127.0.0.1:8001 in your browser. On Windows, use `py server.py` if `python` is not recognised. Press Ctrl+C to stop. To specify another port or database, run:

```bash
python server.py --port 8081 --db ./private-data/attempts.sqlite3
```

The Python backend provides static serving, health checks, a validated anonymous attempt-summary API, a rubric-score update API for locally recorded attempts, SQLite persistence, and a server summary CSV export. It does **not** send/store writing text, teacher feedback, or nicknames on the server. The full student response, feedback, and teacher workspace are held in the browser. The browser does not automatically backfill earlier static attempts to the backend, and imported submissions are reviewed only in the teacher's browser.

The server binds only to 127.0.0.1 and is deliberately not a public school server. Do not expose this demonstration API publicly. Centralised production accounts and sharing require a separately hosted authenticated backend, HTTPS, role-based access, retention/deletion controls and suitable school privacy safeguards. The database is stored outside the repository by default.

## Writing curriculum

WriteQuest includes 24 missions; eight skill drills (5 typed answers each = 40 exercises), 16 extended or short writing tasks, model answers for every writing task, and original summary sources.

| Stage | Reference | Writing focus |
|---|---|---|
| 1 | Grade 5 inspired | Word order, basic grammar, personal description |
| 2 | Grade 4 inspired | Tense, articles, short notes and postcards |
| 3 | Grade 3 inspired | Connected sentences, friendly email, narrative |
| 4 | Pre-2 inspired | Paragraphs, reasons, practical emails |
| 5 | Pre-2 Plus inspired | Supported opinions, concise summaries |
| 6 | Grade 2 inspired | Coherent essays and qualified summaries |
| 7 | Pre-1 inspired | Critical arguments and analytical summaries |
| 8 | Grade 1 inspired | Nuanced arguments and advanced synthesis |

Each level is independently designed for learning, not official EIKEN test materials, timings, word targets, a validated placement test, or an official score. The prompts, source texts, and model responses are original. The assessment measures a limited sample of writing—not listening, speaking, or a complete proficiency profile.

## Assessment and scoring

- **Typed skill drills:** exact-match checking against specified acceptable answers, with whitespace and curly apostrophes/quotes normalised. Capitalisation, spelling and punctuation count. Correct alternatives outside the prepared answer set may not match; a teacher should review them. Each drill has 5 questions, explanations and accepted examples. Mastery at 4/5.
- **Open-ended writing:** live word count and the suggested range, a self-check list, a planning scaffold in practice mode, and one model response after submission. Word count uses Unicode words with internal apostrophes/hyphens. Word count and completion do not measure writing quality. There is no automated essay grading or automatic grammar scoring. Drafts autosave in the browser.
- **Practice:** untimed with hints/planning guidance and normal browser spelling features.
- **Timed challenge:** no drill hints or writing scaffold, countdown, and automatic submission at the deadline while the mission is open. If the learner leaves or refreshes, the saved draft can be resumed; the deadline does not pause. On resuming an expired challenge, the draft submits immediately. Time shown is elapsed wall-clock time. Browser spelling features are requested off in challenge mode but keyboards may ignore that setting. This is low-stakes practice, not a secure examination.
- **Teacher rubric:** content/task fulfilment, organisation/cohesion, vocabulary/expression, and grammar/mechanics. Each is scored 0–4, total 16. The teacher can enter written feedback and download it. A writing mission is mastered when a teacher has awarded at least 12/16 on a submission in the learner's browser. Writing completion counts when at least one word is submitted; XP is a participation reward, not a proficiency measure. Learners and teachers sharing a device can modify the local scores—there is no secure teacher login.
- **Progress:** first nonempty writing submission earns 60 XP; the best drill percentage contributes up to 100 XP; each mastered mission adds 50 XP. Retaking the same mission cannot generate unlimited points. The level map recommends the first incomplete stage but does not lock later levels.
- **Mobile:** separate prompt/editor tabs on phones, touch-friendly controls, a sticky timer and word count, autosaved drafts, and a desktop two-column workspace.

## Teacher workflow on GitHub Pages

**Student**
1. Open the site, choose a nickname, and write a submission.
2. After submitting, select **Download submission**. Or use My portfolio → Export writing for a package of their own writing.
3. Send the JSON file to the teacher through the school's approved channel. Files contain the learner nickname, writing text, task ID, date, and timing. Avoid real names, addresses or personal identifiers.

**Teacher**
1. Open WriteQuest on your own device and select **Teacher assessment → Import student submissions**.
2. Choose the student's JSON file. The app imports writing tasks, validates structure, and ignores duplicate IDs. Imported results do not count toward the teacher's own learner XP.
3. Read the task, model and actual response. Score all four rubric categories and add feedback.
4. Download the graded writing as a text file or export the writing assessment CSV for spreadsheet use. Local skill drills can also be exported to CSV.

The teacher's grade stays on the teacher's device unless they send the downloaded feedback/report to the student. There is no automatic cross-device sync or grade-return import in this version. On a shared device, the saved teacher rating is visible in the learner's portfolio.

## Files

- `index.html` — app structure.
- `styles.css` — responsive layouts and colours.
- `content.js` — original exercises, prompts, model answers and rubric.
- `app.js` — missions, drafts, local progress, scoring, exports, importing, teacher assessment.
- `server.py` — optional local HTTP API and SQLite summary storage.
- `.nojekyll` — ensures GitHub Pages serves the static files as provided.

Students should not include sensitive information in responses. Browser storage can disappear if cleared or when using private browsing. Download submissions/drafts as backups. Avoid committing student exports or databases into a public repository. Teaching model responses and accepted drill answers are visible in the source; this is not a secure exam application.

Level information: https://www.eiken.or.jp/eiken/en/grades/
