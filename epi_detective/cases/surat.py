"""Case 4 — The Surat Plague, 1994.

India's largest outbreak panic in modern history: more people fled the city
than the disease had victims. This case teaches information epidemiology —
the art of distinguishing confirmed data from rumour when conflicting reports
are arriving faster than the facts.

Teaching goals:
* Confirmed / Suspected / Rumour: the difference between a WHO field cable
  and a newspaper headline during an outbreak.
* The infodemic: misinformation spreading faster and further than the disease.
* Pneumonic vs. bubonic plague: different transmission routes, completely
  different isolation protocols.
* Proportionate response: calibrating action to confirmed evidence — not to
  media panic — saves more lives than either under- or over-reacting.
"""

import pygame

from ..engine import theme as T
from ..engine import ui
from ..engine.scene import Scene
from ..engine.screens import StoryScene, DecisionScene, _draw_paper_texture
from . import CaseResultScene, stars_from_attempts

ACCENT = T.GOLD

CONFIRMED = "confirmed"
VERIFY    = "verify"
RUMOR     = "rumor"

CLASSIFY_LABELS = {
    CONFIRMED: "Confirmed Data",
    VERIFY:    "Needs Verification",
    RUMOR:     "Rumour / Unreliable",
}
CLASSIFY_COLORS = {
    CONFIRMED: T.GREEN,
    VERIFY:    T.GOLD,
    RUMOR:     T.CRIMSON,
}
CLASSIFY_BG = {
    CONFIRMED: (216, 236, 216),
    VERIFY:    (248, 238, 208),
    RUMOR:     (238, 212, 210),
}

# ---------------------------------------------------------------------------
# Six dispatches that arrive on a WHO field coordinator's desk in Surat.
# Three are confirmed data, two are rumour, one needs urgent verification.
# ---------------------------------------------------------------------------
REPORTS = [
    {
        "id": "newspaper",
        "source": "Surat Evening News",
        "date": "22 Sept 1994",
        "headline": "PLAGUE KILLS THOUSANDS IN SURAT",
        "body": (
            "The black death has returned to Surat. Eyewitnesses report bodies "
            "piling in the streets of Rander district. Hospitals are overwhelmed "
            "and turning patients away. Unofficial estimates put the death toll "
            "above 2,000, with tens of thousands infected. Panicked citizens are "
            "fleeing the city by rail and road in scenes of mass hysteria."
        ),
        "correct": RUMOR,
        "feedback": (
            "No named sources, no verifiable numbers, no attribution. The "
            "confirmed WHO death toll was 52. Sensational language with nothing "
            "checkable is the signature of the infodemic — fear spreading faster "
            "and further than the disease itself."
        ),
    },
    {
        "id": "who_cable",
        "source": "WHO Field Investigation Team — Surat",
        "date": "24 Sept 1994",
        "headline": "Pneumonic Plague Confirmed — 52 Deaths, 693 Suspected",
        "body": (
            "Field team completed direct on-site investigation. Laboratory "
            "confirmation of Yersinia pestis, pneumonic form, from the National "
            "Institute of Communicable Diseases (NICD), New Delhi. Confirmed "
            "deaths: 52. Suspected cases: 693. Cases responding to doxycycline "
            "and streptomycin. Recommend respiratory isolation, antibiotic "
            "prophylaxis for close contacts, and international health notification "
            "using accurate confirmed case counts."
        ),
        "correct": CONFIRMED,
        "feedback": (
            "WHO field teams conduct direct on-site investigation with laboratory "
            "confirmation. This is primary evidence — the gold standard in "
            "outbreak response. Note the gap: 52 confirmed deaths against the "
            "newspaper's 'thousands'."
        ),
    },
    {
        "id": "hospital_log",
        "source": "Surat Civil Hospital — Admission Register",
        "date": "21–23 Sept 1994",
        "headline": "172 Admissions: Fever, Cough, Haemoptysis",
        "body": (
            "21 Sept: 34 admissions presenting with fever, productive cough, "
            "and blood-tinged sputum. 22 Sept: 88 admissions, 11 deaths. "
            "23 Sept: 50 admissions, 7 deaths. All patients from Rander and "
            "Katargam districts. Doxycycline treatment initiated 22 Sept. "
            "Admission rate declining after antibiotic treatment begins."
        ),
        "correct": CONFIRMED,
        "feedback": (
            "Official hospital records with dates, numbers, and clinical detail. "
            "The declining admission rate after antibiotics is critical: plague "
            "responds to treatment. This is the kind of data that guides a "
            "proportionate response instead of panic."
        ),
    },
    {
        "id": "anonymous",
        "source": "Anonymous Call — Ministry of Health Hotline",
        "date": "23 Sept 1994",
        "headline": "\"500 Dead on My Street Alone\"",
        "body": (
            "Caller refused to give name or address. Claims to have personally "
            "seen hundreds of bodies in the streets of Surat. States the "
            "government is hiding the true death toll and that everyone in "
            "the hospital is dying. Caller was highly distressed and "
            "disconnected before further details could be obtained. No "
            "verifiable information was provided."
        ),
        "correct": RUMOR,
        "feedback": (
            "Anonymous, no verifiable details, extreme claims contradicting "
            "official hospital records. Fear and rumour spread exponentially "
            "during outbreaks — this caller may believe every word. That does "
            "not make it data. Document it; do not act on it as evidence."
        ),
    },
    {
        "id": "railway",
        "source": "Mumbai Central Station — Railway Medical Officer",
        "date": "25 Sept 1994",
        "headline": "12 Surat Passengers: Fever & Cough Cluster",
        "body": (
            "12 passengers from the 06:15 Surat Express presenting with fever "
            "(over 38.5 C), productive cough, and fatigue. All departed Surat "
            "within the past 48 hours during the mass exodus. Referred to "
            "isolation ward. Samples sent to NICD; laboratory results pending. "
            "Two passengers in serious condition."
        ),
        "correct": VERIFY,
        "feedback": (
            "A named official, specific numbers, clinical detail — credible, "
            "but not yet lab-confirmed. This is exactly what needs urgent "
            "verification: the mass exodus may be seeding cases in other cities. "
            "Do not dismiss it, and do not act on it as confirmed. Verify now."
        ),
    },
    {
        "id": "rodent",
        "source": "Surat Municipal Corporation — Sanitation Dept",
        "date": "19 Sept 1994",
        "headline": "Post-Flood Rodent Surge: Rander & Katargam",
        "body": (
            "Following August 1994 Tapi River flooding, sanitation teams report "
            "a significant increase in rodent activity in low-lying districts. "
            "Approximately 10,000 dead rats collected from Rander and Katargam "
            "over two weeks prior. Flea activity noted on recovered carcasses. "
            "Standard post-flood fumigation protocols initiated 15 Sept."
        ),
        "correct": CONFIRMED,
        "feedback": (
            "Municipal sanitation records are verifiable official data. Dead "
            "rats with fleas after a flood is the classic ecological trigger for "
            "plague: fleas abandon dead hosts and seek living ones. Dated 19 "
            "Sept — before the first hospital cases — this is the probable "
            "source of the outbreak."
        ),
    },
]

# ---------------------------------------------------------------------------
# Layout constants
# ---------------------------------------------------------------------------
_CARD_X  = 40
_CARD_Y  = 152
_CARD_W  = 345
_CARD_H  = 64
_CARD_GAP = 8

_DETAIL = pygame.Rect(402, 148, 658, 420)
_BTN_Y  = 582


def _report_card_rect(i):
    return pygame.Rect(_CARD_X, _CARD_Y + i * (_CARD_H + _CARD_GAP),
                       _CARD_W, _CARD_H)


# ---------------------------------------------------------------------------
class SourceTriageScene(Scene):
    """Classify six conflicting reports before deciding the outbreak response."""

    allow_escape = True

    def __init__(self, manager, attempts):
        super().__init__(manager)
        self.attempts = attempts
        self.selected  = None      # index into REPORTS
        self.classified = {}       # report id → CONFIRMED / VERIFY / RUMOR

        btn_w, btn_h, gap = 198, 46, 9
        total_btn_w = 3 * btn_w + 2 * gap
        bx0 = _DETAIL.x + (_DETAIL.w - total_btn_w) // 2
        self.classify_btns = []
        for i, (key, label) in enumerate(CLASSIFY_LABELS.items()):
            rect = (bx0 + i * (btn_w + gap), _BTN_Y, btn_w, btn_h)
            col  = CLASSIFY_COLORS[key]
            btn  = ui.Button(rect, label, (lambda k=key: self._classify(k)),
                             color=col, size=17, enabled=False)
            self.classify_btns.append((key, btn))

        self.proceed_btn = ui.Button(
            (T.WIDTH // 2 - 155, T.HEIGHT - 68, 310, 50),
            "Assess the evidence  »", self._proceed,
            color=ACCENT, enabled=False)
        self.back_btn = ui.Button(
            (40, T.HEIGHT - 58, 120, 42), "« Menu",
            self._menu, color=T.PAPER_DARK, text_color=T.INK_SOFT, size=18)

    def on_escape(self):
        self._menu()

    def _menu(self):
        from ..menu import CaseSelectScene
        self.go(CaseSelectScene(self.manager))

    def _select(self, idx):
        self.selected = idx
        for _, btn in self.classify_btns:
            btn.enabled = True

    def _classify(self, key):
        if self.selected is None:
            return
        rep = REPORTS[self.selected]
        self.classified[rep["id"]] = key
        if len(self.classified) == len(REPORTS):
            self.proceed_btn.enabled = True

    def _proceed(self):
        wrong = sum(
            1 for rep in REPORTS
            if self.classified.get(rep["id"]) != rep["correct"]
        )
        self.attempts["wrong"] = self.attempts.get("wrong", 0) + wrong
        self.go(_plague_type_scene(self.manager, self.attempts))

    def handle_event(self, event):
        self.back_btn.handle(event)
        self.proceed_btn.handle(event)
        for _, btn in self.classify_btns:
            btn.handle(event)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._click(event.pos)

    def _click(self, pos):
        for i in range(len(REPORTS)):
            if _report_card_rect(i).collidepoint(pos):
                self._select(i)
                return

    def update(self, dt):
        pass

    def draw(self, surf):
        surf.fill(T.PAPER)
        _draw_paper_texture(surf)
        surf.blit(ui.render_text("Surat, India — September 1994", 30, T.INK,
                  "serif", bold=True), (60, 56))
        surf.blit(ui.render_text(
            "Six dispatches have reached your desk. "
            "Classify each one before you decide the response.",
            18, T.INK_SOFT, italic=True), (62, 98))

        done = len(self.classified)
        prog_col = T.GREEN if done == len(REPORTS) else T.INK_SOFT
        prog = ui.render_text(f"{done} of {len(REPORTS)} classified",
                               18, prog_col, bold=(done == len(REPORTS)))
        surf.blit(prog, (T.WIDTH - prog.get_width() - 40, 98))

        self._draw_report_list(surf)
        self._draw_detail_panel(surf)

        for _, btn in self.classify_btns:
            btn.draw(surf)
        self.proceed_btn.draw(surf)
        self.back_btn.draw(surf)

    def _draw_report_list(self, surf):
        for i, rep in enumerate(REPORTS):
            r   = _report_card_rect(i)
            cl  = self.classified.get(rep["id"])
            sel = (i == self.selected)

            bg     = CLASSIFY_BG[cl] if cl else T.PANEL
            border = CLASSIFY_COLORS[cl] if cl else (ACCENT if sel else T.PANEL_LINE)
            ui.draw_panel(surf, r, color=bg, line=border, radius=9)

            if sel:
                pygame.draw.rect(surf, ACCENT, (r.x, r.y, 4, r.h),
                                 border_top_left_radius=9,
                                 border_bottom_left_radius=9)

            surf.blit(ui.render_text(rep["source"], 11, T.INK_SOFT, italic=True),
                      (r.x + 14, r.y + 6))

            head = rep["headline"]
            if len(head) > 42:
                head = head[:41] + "…"
            hl_col = CLASSIFY_COLORS[cl] if cl else T.INK
            surf.blit(ui.render_text(head, 14, hl_col, bold=True),
                      (r.x + 14, r.y + 26))

            tag_col = CLASSIFY_COLORS[cl] if cl else T.INK_SOFT
            tag_txt = CLASSIFY_LABELS[cl] if cl else "click to read & classify"
            tag_ital = cl is None
            surf.blit(ui.render_text(tag_txt, 11, tag_col, italic=tag_ital,
                      bold=(cl is not None)), (r.x + 14, r.y + 47))

    def _draw_detail_panel(self, surf):
        r = _DETAIL
        ui.draw_panel(surf, r, color=T.PANEL, line=ACCENT, radius=14)

        if self.selected is None:
            ui.blit_center(surf,
                ui.render_text("← Select a dispatch to read it",
                               20, T.INK_SOFT, italic=True),
                r.center)
            return

        rep = REPORTS[self.selected]
        cl  = self.classified.get(rep["id"])

        # Source & date header
        surf.blit(ui.render_text(rep["source"], 13, T.INK_SOFT, italic=True),
                  (r.x + 20, r.y + 14))
        date_img = ui.render_text(rep["date"], 13, T.INK_SOFT)
        surf.blit(date_img, (r.right - date_img.get_width() - 20, r.y + 14))
        pygame.draw.line(surf, T.PANEL_LINE,
                         (r.x + 16, r.y + 40), (r.right - 16, r.y + 40), 1)

        # Headline
        hl_col = CLASSIFY_COLORS.get(cl, ACCENT)
        ui.draw_paragraph(surf, rep["headline"],
                          (r.x + 20, r.y + 50), r.w - 40,
                          size=20, bold=True, color=hl_col, kind="serif")

        # Body (clipped so it never bleeds into the feedback zone)
        clip = surf.get_clip()
        surf.set_clip(pygame.Rect(r.x + 8, r.y + 96, r.w - 16, 158))
        ui.draw_paragraph(surf, rep["body"],
                          (r.x + 20, r.y + 98), r.w - 40,
                          size=16, color=T.INK, line_spacing=4)
        surf.set_clip(clip)

        # Feedback (shown after classification, clipped to remaining panel space)
        if cl:
            fy = r.y + 268
            pygame.draw.line(surf, T.PANEL_LINE,
                             (r.x + 16, fy), (r.right - 16, fy), 1)
            correct = (cl == rep["correct"])
            verdict = ("Correct." if correct
                       else f"Reconsider — should be: {CLASSIFY_LABELS[rep['correct']]}")
            surf.blit(ui.render_text(verdict, 14,
                                     T.GREEN if correct else T.CRIMSON,
                                     bold=True),
                      (r.x + 20, fy + 8))
            surf.set_clip(pygame.Rect(r.x + 8, fy + 30,
                                      r.w - 16, r.bottom - (fy + 34)))
            ui.draw_paragraph(surf, rep["feedback"],
                              (r.x + 20, fy + 30), r.w - 40,
                              size=14, color=T.INK_SOFT, line_spacing=3)
            surf.set_clip(clip)


# ---------------------------------------------------------------------------
def _plague_type_scene(manager, attempts):
    options = [
        {"text": "Pneumonic plague — spread person-to-person through "
                 "respiratory droplets",
         "correct": True,
         "feedback": (
             "Correct. The hospital log shows fever, cough, and blood-tinged "
             "sputum — classic pneumonic plague. Unlike bubonic (spread by "
             "flea bites), pneumonic spreads directly between people through "
             "the air. This changes everything: isolation must be respiratory, "
             "not just flea-control."
         )},
        {"text": "Bubonic plague — spread by flea bites from infected rats",
         "correct": False,
         "feedback": (
             "Bubonic plague is the classic form from the Black Death — swollen "
             "lymph nodes (buboes), flea-borne transmission. But the hospital "
             "log shows respiratory symptoms: cough, haemoptysis, breathing "
             "difficulty. This is the pneumonic form, which spreads directly "
             "between people. The rodent report explains the SOURCE, not the "
             "current transmission route."
         )},
        {"text": "Septicaemic plague — a bloodstream infection with no "
                 "clear transmission pattern",
         "correct": False,
         "feedback": (
             "Septicaemic plague is a complication where bacteria enter the "
             "bloodstream — it can arise from either bubonic or pneumonic "
             "cases, but is not itself a transmission route. The hospital "
             "presentation (fever, cough, blood-tinged sputum) points clearly "
             "to pneumonic plague as the active form here."
         )},
    ]
    return DecisionScene(
        manager,
        title="Identify the Threat",
        prompt="The hospital log shows fever, productive cough, and "
               "blood-tinged sputum in patients from Rander district. "
               "The rodent report shows dead rats with fleas from the "
               "same area. What form of plague is spreading — and how?",
        subtitle="Your answer determines the entire isolation protocol.",
        options=options,
        accent=ACCENT,
        attempts_holder=attempts,
        on_solved=lambda: manager.switch(_response_scene(manager, attempts)),
    )


def _response_scene(manager, attempts):
    options = [
        {"text": "Targeted response: isolate confirmed cases, antibiotic "
                 "prophylaxis for contacts, public accurate case counts, "
                 "international health alert",
         "correct": True,
         "feedback": (
             "Proportionate and evidence-based. Isolation stops pneumonic "
             "spread; antibiotics work on plague; accurate public numbers "
             "shrink the rumour vacuum. When the public sees 52 confirmed "
             "deaths — not 'thousands' — alongside treatment success data, "
             "panic has less to feed on."
         )},
        {"text": "Full national emergency: evacuate all of Surat, close all "
                 "airports, ban travel from India",
         "correct": False,
         "feedback": (
             "This is what the panic demanded — but it caused more harm than "
             "the disease. The real Surat exodus of 300,000+ people spread "
             "suspected cases to Mumbai, Delhi, and beyond, and cost an "
             "estimated 2 billion US dollars in economic damage. Overreacting to "
             "rumour amplifies both spread and harm. Response must match "
             "confirmed evidence."
         )},
        {"text": "Treat cases quietly and delay public announcements until "
                 "full data is in hand",
         "correct": False,
         "feedback": (
             "Silence fills with rumour. When authorities say nothing, the "
             "newspaper's 'thousands dead' becomes the only story — and "
             "300,000 people make their own decision to flee. Transparency "
             "with accurate numbers is itself a public health intervention: "
             "it competes with the infodemic."
         )},
    ]
    return DecisionScene(
        manager,
        title="Calibrate the Response",
        prompt="You now know: pneumonic plague, 52 confirmed deaths, 693 "
               "suspected cases, cases responding to antibiotics. The "
               "city is beginning to panic and people are fleeing. "
               "What is the right response?",
        subtitle="Too much and you accelerate the panic. Too little and "
                 "the disease spreads. Aim at the evidence.",
        options=options,
        accent=ACCENT,
        attempts_holder=attempts,
        on_solved=lambda: manager.switch(_debrief(manager, attempts)),
    )


def _debrief(manager, attempts):
    pages = [
        {"speaker": "The Outcome",
         "text": "The WHO confirmed 52 deaths and 693 suspected cases — "
                 "numbers dwarfed by the response. An estimated 300,000 "
                 "people fled Surat within 48 hours, potentially seeding "
                 "cases in Mumbai, Delhi, and beyond. The economic damage "
                 "from the panic — trade bans, flight cancellations, "
                 "quarantines — reached an estimated 2 billion US dollars.",
         "label": "Case 4 — The Surat Plague"},
        {"speaker": "The Infodemic",
         "text": "The disease killed 52. The panic did far more damage. "
                 "When official sources said nothing, the newspaper's "
                 "'thousands dead' filled the vacuum. The mass exodus was "
                 "itself an epidemiological event: healthy people fleeing "
                 "carried the risk with them. Misinformation in an outbreak "
                 "is not just wrong — it is deadly.",
         "label": "When fear spreads faster than facts"},
        {"speaker": "Your detective toolkit",
         "text": "• Classify your sources before you act: confirmed data, "
                 "pending verification, and rumour each demand a different "
                 "response.\n"
                 "• Transparency with accurate numbers competes with the "
                 "infodemic — silence feeds it.\n"
                 "• Proportionate response to evidence saves more lives than "
                 "either panic or suppression.\n"
                 "• The ecological clue (dead rats + fleas + flood) preceded "
                 "the outbreak — surveillance finds these patterns early."},
    ]
    stars = stars_from_attempts(attempts["wrong"])
    takeaways = [
        "Classify sources: confirmed data, pending verification, and rumour.",
        "Transparency with accurate case counts competes with the infodemic.",
        "Proportionate response to evidence — not to headlines — saves lives.",
    ]
    real = (
        "The real Surat outbreak of September 1994 was contained within weeks "
        "using antibiotics. The WHO confirmed 52 deaths. But the panic of "
        "300,000 fleeing residents caused an estimated 2 billion US dollars in damage. "
        "The case became a landmark study in 'information epidemiology' — the "
        "science of managing the flow of health information during a crisis."
    )
    return StoryScene(
        manager, pages,
        on_done=lambda: manager.switch(
            CaseResultScene(manager, "surat", stars, takeaways, real)),
        title="Case Debrief", accent=ACCENT)


# ---------------------------------------------------------------------------
def build(manager):
    attempts = {"wrong": 0}
    pages = [
        {"speaker": "Dispatch",
         "text": "Surat, Gujarat, India — 22 September 1994. Reports are "
                 "flooding in from India's sixth-largest city: plague has "
                 "broken out. The newspapers say thousands are dead. Trains "
                 "are packed with people fleeing. Your phone will not stop "
                 "ringing. You are a World Health Organization (WHO) field "
                 "coordinator. Before you can act, you must know what is "
                 "actually true.",
         "label": "Case 4 — The Surat Plague"},
        {"speaker": "The problem",
         "text": "Every outbreak generates two epidemics: the disease, and "
                 "the rumour. Reports arrive from newspapers, anonymous "
                 "callers, hospital registers, WHO field teams, and railway "
                 "officers — all saying different things, some wildly "
                 "contradicting others. Acting on the wrong one will kill "
                 "people. Ignoring the right one will too.",
         "label": "Two epidemics at once"},
        {"speaker": "Your mission",
         "text": "Six dispatches are on your desk. Your first task is not "
                 "to respond — it is to read carefully and classify what "
                 "you actually know: confirmed data, information that needs "
                 "urgent verification, and rumour. Only then can you "
                 "calibrate your response to the evidence.",
         "label": "Objective: triage the information before the response"},
    ]
    return StoryScene(
        manager, pages,
        on_done=lambda: manager.switch(SourceTriageScene(manager, attempts)),
        title="The Surat Plague", accent=ACCENT)
