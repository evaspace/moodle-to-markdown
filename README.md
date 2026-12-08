# moodle-to-markdown

Download every course you follow on a Moodle site and keep it as a folder of Markdown files: sections, pages,
quiz reviews with their corrections, assignments, links, videos and attached files. Formulas stay LaTeX (`$...$`,
`$$...$$`), so the notes open as they are in Obsidian, VS Code or any KaTeX/MathJax viewer.

<img src="docs/sample.png" width="820" alt="Left: the Wordsworth section of the course English: The Lake Poets on the public Moodle demo site, with a video, a PDF, a page, a link and an assignment. Right: the README.md that moodle-to-markdown wrote for that section, listing the same page, link, PDF and assignment as Markdown links, with the assignment instructions quoted">

The capture above is a real run on the public demo site [school.moodledemo.net](https://school.moodledemo.net)
(account `student`, password shown on its login page):

```bash
python main.py --url https://school.moodledemo.net -u student -p moodle26 --course 54 --no-files
```

Written for [EPITA Doomscrolling](https://epitadoomscrolling.pierref.eu), an exam training site for EPITA prépa
students built from their Moodle courses. By [Morgan Pierrefeu](https://morgan.pierref.eu).

## Install

```bash
git clone https://github.com/evaspace/moodle-to-markdown
cd moodle-to-markdown
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

## Log in

Pick whichever your Moodle allows.

- Username and password, for sites with a local Moodle login: `-u NAME -p PASSWORD`.
- Session cookie, for single sign-on (Microsoft, Google, CAS, Shibboleth): log in with your browser, copy the
  `MoodleSession` cookie (developer tools, Storage, Cookies) and pass `--cookie VALUE`. Run without any option
  and the tool asks for it. It expires when you log out.
- Web service token, from Moodle Preferences, Security keys: `--token VALUE`.

The cookie and the password give access to your whole account: keep them out of shared folders and commits.

## Use

```bash
python main.py --url https://moodle.example.edu --list            # list your courses, download nothing
python main.py --url https://moodle.example.edu                   # every course
python main.py --url https://moodle.example.edu -c 6363 -c Maths  # some courses, by id or by name
python main.py --url https://moodle.example.edu --no-files        # Markdown only, no PDFs
```

`-o` sets the output folder (default `EPITA_Moodle_Notes`), `--download-videos` fetches videos with yt-dlp instead
of linking them. Defaults live in `config.py`.

Each run writes one folder per course, one per section, and inside them `pages/`, `qcms/` and `fichiers/`, each
with a `README.md` index. Generated headings are in French. A second run rewrites the Markdown and skips files
already downloaded. Text you write under the « Mes Notes Personnelles » heading at the bottom of an index survives
the next run.

## Convert the attached files

`batch_convert.py` turns the downloaded PDFs, Word, PowerPoint and Excel files into Markdown with
[MarkItDown](https://github.com/microsoft/markitdown), in a second folder that mirrors the first one.

```bash
python batch_convert.py --source EPITA_Moodle_Notes --target EPITA_Moodle_Notes_MD --test-limit 15
python batch_convert.py --source EPITA_Moodle_Notes --target EPITA_Moodle_Notes_MD
```

With `--mistral-key` (or `MISTRAL_API_KEY`), each converted file is also sent to the Mistral API to tidy tables
and formulas. That sends your course files to Mistral and uses your Mistral quota; without the key nothing leaves
your machine except the requests to your Moodle.

## How it reads Moodle

- With a token, the course list and contents come from the web service API; with a cookie, from the course pages
  themselves, so it also works where the mobile API is turned off.
- Formulas are taken from MathJax scripts, TeX filter images, `\( \)` and `\[ \]` delimiters and the
  `[mathjaxinline]` / `[mathjax]` tags some sites print as text, and kept untouched (no escaped underscores).
- Quizzes are exported from your past attempts: each question, its options with the one you ticked, and the
  correction. A quiz you never attempted gives only its title and rules.

## Tests

```bash
python -m unittest discover tests
```

## License

MIT
