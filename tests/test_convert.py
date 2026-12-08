import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from md_converter import html_to_markdown
from moodle_client import MoodleClient

REVIEW = """
<div class="que multichoice deferredfeedback incorrect">
  <div class="info"><h3 class="no">Question <span class="qno">1</span></h3>
    <div class="grade">Note de 0,00 sur 1,00</div></div>
  <div class="content"><div class="formulation clearfix">
    <div class="qtext"><p>Soit [mathjaxinline] u_n = \\sqrt{n^2+n} - n [/mathjaxinline]. Limite ?</p></div>
    <div class="ablock"><div class="answer">
      <div class="r0"><input type="radio" name="q1" value="0" id="a0">
        <div class="d-flex w-auto" data-region="answer-label"><span class="answernumber">a. </span>
          <div class="flex-fill ml-1">[mathjaxinline]\\frac{1}{2}[/mathjaxinline]</div></div></div>
      <div class="r1"><input type="radio" name="q1" value="1" id="a1" checked="checked">
        <div class="d-flex w-auto" data-region="answer-label"><span class="answernumber">b. </span>
          <div class="flex-fill ml-1">[mathjaxinline]+\\infty[/mathjaxinline]</div></div></div>
    </div></div>
  </div>
  <div class="outcome"><div class="feedback"><div class="rightanswer">La réponse correcte est : [mathjaxinline]\\frac{1}{2}[/mathjaxinline]</div></div></div>
  </div>
</div>
"""

COURSE = """
<html><head><title>S1 Maths</title></head><body><h1 class="h2">S1 Maths</h1>
<ul class="topics"><li id="section-1" class="section course-section main">
  <h3 class="sectionname">Suites</h3>
  <ul class="section"><li class="activity activity-wrapper modtype_forum" id="module-7">
    <div class="activity-item"><div class="activity-basis"><div class="activity-grid">
      <div class="activity-name-area activity-instance"><div class="activityname">
        <a href="https://moodle.example/mod/forum/view.php?id=7"><span class="instancename">Annonces</span></a>
      </div></div><div class="activity-information"></div>
    </div></div></div>
  </li><li class="activity activity-wrapper modtype_label" id="module-8">
    <div class="activity-item"><div class="activity-altcontent contentwithoutlink"><p>Lire avant le TD</p></div></div>
  </li></ul>
</li></ul></body></html>
"""


class Convert(unittest.TestCase):
    def test_mathjax_tags_become_dollars(self):
        out = html_to_markdown("<p>Soit [mathjaxinline] u_n [/mathjaxinline] et [mathjax]a_n < b_n[/mathjax]</p>")
        self.assertIn("$u_n$", out)
        self.assertIn("$$\na_n < b_n\n$$", out)
        self.assertNotIn("mathjax", out)

    def test_underscore_kept_in_tex(self):
        self.assertIn("$x_{n+1} = x_n^2$", html_to_markdown(r"<p>\(x_{n+1} = x_n^2\)</p>"))

    def test_bare_link_stays_readable(self):
        url = "https://moodle.example/pluginfile.php/1/mod_label/intro/a_b.mp4"
        self.assertEqual(html_to_markdown(f'<a href="{url}">{url}</a>'), f"<{url}>")

    def test_video_becomes_link(self):
        url = "https://moodle.example/pluginfile.php/1/mod_label/a_b.mp4"
        out = html_to_markdown(f'<p><video controls><source src="{url}">{url}</video> Listen.</p>')
        self.assertEqual(out, f"<{url}> Listen.")

    def test_html_entities_unescaped_in_tex(self):
        self.assertIn("$a < b$", html_to_markdown(r"<p>\(a &lt; b\)</p>"))

    def test_quiz_options_once_each(self):
        client = MoodleClient()
        with mock.patch.object(client.session, "get", return_value=mock.Mock(text=REVIEW)):
            [q] = client._scrape_quiz_review("https://moodle.example/review")
        self.assertEqual(
            q["answers"],
            [{"text": r"a. $\frac{1}{2}$", "checked": False}, {"text": r"b. $+\infty$", "checked": True}],
        )

    def test_course_activities_once_each(self):
        client = MoodleClient("https://moodle.example")
        with mock.patch.object(client.session, "get", return_value=mock.Mock(text=COURSE)):
            course = client._scrape_course_page(1)
        [section] = course["sections"]
        self.assertEqual([(m["type"], m["name"]) for m in section["modules"]], [("forum", "Annonces"), ("label", "Note d'information")])

    def test_credentials_are_posted(self):
        client = MoodleClient("https://moodle.example")
        with mock.patch.object(client.session, "post", return_value=mock.Mock(json=lambda: {"token": "t"})) as post:
            self.assertTrue(client.authenticate_with_credentials("student", "pw"))
        self.assertEqual(post.call_args.kwargs["data"]["password"], "pw")
        self.assertEqual(client.token, "t")


if __name__ == "__main__":
    unittest.main()
