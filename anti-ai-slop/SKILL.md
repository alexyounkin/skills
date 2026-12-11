---
name: anti-ai-slop
description: >-
  Detect and remove AI "slop" from prose so the writing reads as human-authored.
  Use when writing, drafting, editing, reviewing, or rewriting any prose:
  articles, essays, docs, emails, marketing copy, social posts, READMEs, release
  notes. Catches AI tells (banned openers and filler, business jargon, X-not-Y
  contrasts, false agency, passive voice, em-dash and bullet overuse, rule-of-three
  cadence, tidy closing aphorisms, and uniform rhythm), catches the cadence and
  syntax tells that survive a surface edit (paragraph pinning, parataxis, summary
  beats, landing sentences, setup/payoff pairs, parallel sentence templates,
  stacked noun phrases, nominalization, performed enthusiasm), and replaces inflated
  importance with concrete mechanism. Merges the rule sets of adewale/anti-slop-writing,
  hardikpandya/stop-slop, and eric-tramel/slop-guard into one filter, plus one
  pattern from petergyang/no-ai-slop.
---

# Anti-AI-Slop

One job: make prose read like a specific human wrote it on purpose, not like a
model filled a template. If a reader could tell an AI produced it, the pass isn't done.

## The one principle everything else serves

**Sharp detail beats inflated significance.**

Slop inflates importance and starves detail. Good writing does the opposite: it
names the actor, the mechanism, the number, the consequence, and lets importance
be earned by what's on the page.

- Bad direction: less detail → bigger words about why it matters.
- Good direction: more detail → the importance is now obvious without claiming it.

Every rule below is a way to catch the bad direction and reverse it.

## Simple, not simpler

Simple means easy to follow. It does not mean stripped of the part that explains
what the thing means or why it matters.

Build the complete thought first. Compress it after the logic is on the page. If
compression removes the mechanism or changes the strength of the claim, the edit
went too far.

- Prefer an actor and a concrete verb: "the Fed held rates" beats "the policy
  stance remained unchanged."
- Translate an abstraction into observable behavior: "buyers pulled back" beats
  "demand softened."
- Name the source of pressure instead of gesturing at it: "higher rates slowed
  refinancing" beats "the environment weighed on activity."
- Keep a technical term when it is the real concept the reader needs. Define it
  through its consequence once, then use the short form after.
- Use jargon only when the precise term is shorter and clearer than translating it.

Run one test before shipping a line: could the reader picture what the actor is
actually doing? If not, it is not simple, it is just short.

## How to use this skill

When **writing**: draft normally, then run **The editing pass** before delivering.

When **reviewing or rewriting** someone's text: run the pass, then return findings
in the **Critique output format**.

Everything lives in this one file. The method runs first, then the three full
catalogs in the second half:

- [Structural Patterns](#structural-patterns): every structural tell with detector + fix
- [Banned Words and Phrases](#banned-words-and-phrases): the complete phrase and word dictionary
- [Before / After](#before--after): worked rewrites that show the bar

Read the method top to bottom once. After that, jump to a catalog when a detector
fires and you need the complete list or a worked example.

## Anchoring to a target voice

Every rule above is subtraction: it removes the machine tells. Subtraction alone
gets you clean, neutral prose, not a *person*. When the job is to sound like a
specific human (a humanizer voice profile, a ghostwrite, a rewrite "in my voice"),
add these positive markers on top of the editing pass.

What a real human voice carries that clean-but-neutral text doesn't:

- **A stance.** The writer believes something and says it without hedging. One
  claim you'd defend beats three you're covering yourself on.
- **Specific reference.** Real names, real tickers, real dates, a number you'd
  only know if you were there. Generic examples read as machine.
- **Contractions and plain verbs.** "doesn't," "you're," "I'd." Use "buy," "ran,"
  "shipped," not "purchase," "executed," "deployed."
- **Asymmetric rhythm.** A two-word sentence next to a twenty-word one. Humans
  don't pace evenly; they speed up on what bores them and slow down on what they
  care about.
- **One idiosyncrasy held consistent.** A recurring framing, a favorite contrast,
  a way of opening. Pick it and keep it across the whole sample so a model can
  learn it.
- **Texture, not flawlessness.** Uniformly perfect copy-editor register is itself a
  tell: every sentence complete, every verb formal, no contraction, no fragment, no
  colloquial slippage anywhere. Humans vary. This is never a licence to ship typos or
  sloppy grammar in client-facing work. The fix is register, not error: let a fragment
  stand, use the plain word, keep the contraction.

To build a voice profile from samples (the input a humanizer tool wants): collect
2 to 3 passages of real writing in the target voice, each 200+ words, run the
editing pass on them so no slop leaks into the anchor, then keep the idiosyncrasies
the pass would otherwise flatten. The samples teach the voice; the editing pass
keeps the voice clean. Both, not one.

## The editing pass

Run these in order. Each step is a detector with a fix. A detector hit is a
**hypothesis, not a verdict**. See [False-positive restraint](#false-positive-restraint)
before you cut anything.

1. **Strip throat-clearing openers.** Delete "Here's the thing," "It turns out,"
   "The truth is," "Let me be clear," "In today's...", "At its core," "When it
   comes to," "It's worth noting." State the point in the first words instead.

2. **Cut filler and meta-commentary.** Remove "Let me walk you through," "In this
   section we'll," "As we'll see," "But that's another post." The piece should
   move, not narrate its own structure.

3. **Kill empty adverbs and intensifiers.** really, just, actually, literally,
   genuinely, simply, truly, deeply, fundamentally, crucially, importantly,
   significantly, interestingly. They add emphasis, not information. Delete or
   replace with the specific thing that makes the claim true.

4. **Replace inflated words with mechanism.** crucial, pivotal, seamless, robust,
   groundbreaking, transformative, comprehensive, meticulous, multifaceted,
   leverage, utilize, foster, delve, underscore, showcase, landscape, tapestry,
   journey, ecosystem, realm. The corporate-register verbs belong here too:
   leverage, underscore, reflect ("the move reflects positioning"), highlight,
   drive, enable, position, unlock. Don't ban on sight. If the word names a concrete
   property, metric, or consequence in the same breath, keep it. Otherwise cut it
   or swap it for the named mechanism.

5. **Fix false agency.** Inanimate things don't act. "The decision emerges,"
   "the data tells us," "the culture shifts," "a complaint becomes a fix." Name
   the human: "The team fixed it that week." If no specific person fits, use "you."

6. **Find the actor in every passive sentence.** "Mistakes were made" → name who.
   "It is believed" → who believes it. Every sentence wants a subject doing something.

7. **Break the X-not-Y reversal.** "Not because X. Because Y." / "It isn't X, it's Y."
   / "The question isn't X, it's Y." State Y directly: "The problem is Y." Drop
   the negation. This is the single most common AI tell. Hunt it hard. The soft
   comparative variants count too and editors reject them just as hard: "a semis story
   more than a broad tech story," "reads more as high beta chop than a real breakdown,"
   "not really a broad red day so much as a rotation day," "likely X rather than Y."
   Same fix: drop the "more than / rather than / so much as" scaffolding and state
   what actually happened as a plain sentence. The mechanism-superiority form counts
   too: "it compounds in ways acquisition can't," "scales in a way retail never will."
   Drop the "in ways that X can't" comparison and name the mechanism on its own.
   This one rule covers a family, and all of it is banned:
   - Antithesis: "X is cheap; Y is expensive" built as a balanced pair for effect.
   - Corrective negation: "This wasn't a selloff. It was a rotation."
   - Contrasting pairs: any two clauses whose only job is to sit against each other.
   - Negative parallelism: "Not for the traders. Not for the desks. Not for anyone."
   - Negative anaphora: consecutive sentences opening on "No..." or "It isn't..."
   The fix is the same every time. Delete the half that says what the thing is not,
   keep the half that says what it is, and give that half a fact it didn't have.

8. **Cut negative listing and dramatic fragmentation.** "Not a X. Not a Y. A Z."
   and "Speed. Quality. Cost. That's it. That's the tradeoff." State Z. Use a
   complete sentence. Trust the content to land without the runway.

9. **Run the flatten test on every punchy line.** Rewrite it flat, cadence removed,
   claim kept. If the flat version still names an actor, mechanism, or limit, the
   line earned its rhythm. If it collapses to a generic statement, the rhythm was
   doing the work. Rewrite with the mechanism. (See detail below.)

10. **Run the connective test at every contrast and section seam.** Restate the
    implied relation in plain prose with a connective: because, although, when,
    once, so that. If you can't supply the connective without inventing the link,
    the structure was empty. Replace it with the named relation.

11. **Remove every em dash.** No exceptions. The em dash is one of the strongest
    AI tells there is, so this skill bans it outright. Recast each one as a comma,
    period, colon, or parentheses. The same goes for the en dash used as
    punctuation. (Hyphens in compound words are fine.)

12. **Break uniform rhythm.** If three sentences in a row are the same length, or
    every paragraph is the same size, the cadence is metronomic. Add one much
    shorter or much longer sentence. Aim for a 3x spread between shortest and longest.
    Voice-overridable: some target voices are deliberately even and flowing and never
    drop to two-word fragments. If the voice profile says "complete thoughts, no
    staccato," honor it and vary length inside longer sentences instead of inserting
    punchy fragments.

13. **Replace rule-of-three cadence.** "X, Y, and Z" triads and stacked three-item
    lists are a reflex. Use two items, or one, or rewrite as prose, unless all
    three carry distinct weight.

14. **Demote listicle scaffolding.** Bold-header blocks, walls of bullets,
    pulled-out blockquotes, and rows of `---` dividers signal machine structure.
    If over ~40% of lines are bullets, write prose. Reserve bold for genuine labels,
    not keyword emphasis mid-sentence.

15. **Remove hedged symmetry and contrastive `while`.** "Whether you're a beginner or
    an expert..." / "X powers A and B, while Y determines C and D." Pick one reader or
    state the controlling mechanism directly. Keep `while` only for actual timing or a
    supported tension whose two sides lead to different consequences.

    The commonest form is the **trailing `while` clause**: a long sentence carrying two
    or three comma breaks, and the last one opens with `while` to hang a final fact off
    the end. "Rates held at 4.25%, the dollar firmed, while gold slipped to $4,090."
    The clause reads like an observation but it is filler; the sentence was already
    over. Cut it, or give the fact its own sentence and say what it means. Search every
    draft for `, while` and justify each hit.

16. **Rewrite the ending.** Cut tidy aphorisms: "Ultimately," "At the end of the
    day," "Sometimes it's not about X, it's about Y," "That's the real lesson."
    A good ending returns to the concrete thing the piece was about, names what
    changed, and stops. End on a specific detail, not a generalization.

17. **Specify every vague declarative.** "The implications are significant," "The
    reasons are structural," "The stakes are high." Name the specific implication,
    reason, or stake. Otherwise cut the sentence.

18. **Delete AI self-disclosure on sight.** "As an AI," "as a language model,"
    "as of my last knowledge cutoff," "I hope this helps." Instant fail in
    authored prose.

19. **Re-read once for voice.** Does it sound like one person who knows the subject,
    or a committee being careful? If careful, cut a hedge and commit to a claim.

## Two generative moves (for drafting, not just cutting)

The pass above is subtraction. When you're drafting in a voice rather than only cleaning
someone else's text, add these two moves:

- **Start mid-thought.** Don't set up what you're about to say before saying it. Open on
  the claim or the concrete case, not on a frame ("What I want to talk about is...",
  "There are three things to know about..."). Cut the runway and begin already moving.
- **Ground the feeling in an observable detail.** Never leave a feeling or claim abstract.
  Not "traders felt trapped." What they did: sold the bottom at 6am, texted the group
  "I'm out," watched it recover by lunch. The specific observable beats the named emotion.

## Cadence and syntax tells (the second pass)

The editing pass above catches words and moves. These catch the shape of the
sentences themselves, which survives a surface clean and is what makes edited AI
prose still read as AI. Run this pass after the editing pass, reading aloud.

- **Paragraph pinning.** The paragraph opens on a noun or claim and closes by
  echoing it, clamping the paragraph shut like a lid. Detector: does the last
  sentence repeat the key term from the first? Delete the closing echo and let the
  paragraph end on whatever fact came last.
- **Parataxis.** Strings of short independent clauses with nothing subordinated.
  "The Fed held. Stocks rallied. Yields backed up." It reads as drum-beat cadence
  rather than thinking. Fix: subordinate the relationship with because, after,
  once, so that. "Stocks rallied after the Fed held, though yields backed up anyway."
- **Summary beats.** A sentence that restates what the previous sentences already
  established: "So the picture is mixed," "Either way, the setup is the same," "The
  result is a market with two speeds." Delete it. If the reader needed it, the
  sentences before it failed and those are what to fix.
- **Landing sentences.** A short weighted line parked at the end of a paragraph for
  impact: "That's the whole game." "It held." Detector: a sentence under six words
  in final position carrying no new fact. Cut it or load it with the fact.
- **Setup and payoff.** One sentence promises, the next delivers: "Then something
  changed." / "Nvidia guided down." Merge them. State the thing that happened in
  one sentence with no runway in front of it.
- **Parallel sentence structure inside a paragraph or slide.** Consecutive sentences or
  bullets built on the same grammatical and punctuation template fail even when the
  nouns differ. Read the first six words and the text after each comma. If three bullets
  repeat "fact, comma + showing/reinforcing/making," rebuild the relationships. Use a
  direct sentence, an explicit cause, two sentences, or separate bullets.
- **Stacked noun phrases.** "A market-wide risk-sentiment repricing event."
  "Portfolio construction methodology improvements." Three or more nouns leaning on
  each other means the verb went missing. Find the verb and put the actor in front
  of it: "Everything repriced at once when funding costs jumped."
- **Nominalization.** Verbs converted into nouns and hung off a weak carrier verb:
  "the implementation of," "provides an indication of," "led to a reduction in."
  Use the verb. "We built it." "It signals." "It cut costs 12%."
- **Hedging qualifiers.** somewhat, relatively, fairly, arguably, largely, to some
  extent, tends to be, in many cases. They lower the temperature of a claim without
  making it more accurate. Delete them, or replace with the number that justifies
  the hedge. Market direction is the one carve-out, where "likely" and the actual
  odds are required by the [market pass](#market-and-finance-content-domain-pass).
- **Performed enthusiasm.** "This is huge." "Love this." "Incredible move by the
  Fed." Exclamation marks in analytical prose. The reader decides what is exciting.
  Replace the reaction with the number that provoked it.
- **The spoken-voice test.** Read every sentence aloud. If you would never say it
  out loud to a person on a call, rewrite it in the words you would use. This test
  catches most of the above on its own and is the fastest one here.

## The two procedural detectors

These are the tools steps 9 and 10 lean on. They catch slop that no word list can,
because they test whether the *structure* is carrying meaning or faking it.

### Flatten test (is the rhythm earning its keep?)

Take any line that sounds quotable or punchy. Rewrite it with all cadence removed,
keeping only the claim. Judge the flat version.

```
Original:  "Durable execution isn't just retry logic. It is a new programming model."
Flattened: "Durable execution is a new programming model."   → generic, says nothing
Fix:       "Durable execution is step-level retry, preserved outputs, and recorded state."
```

If the flattened claim still names an actor, mechanism, number, or limit, keep the
line. If it dissolves into a generality, the rhythm was the only content. Rewrite
around the mechanism.

### Connective test (is the relation real?)

At any contrast or section boundary, state the relation in plain prose with an
explicit connective:

| Relation | Form |
|---|---|
| Cause | Because X, Y becomes possible. |
| Contrast | Although X doesn't solve it, it makes the gap visible. |
| Dependency | Without X, Y can't be inspected. |
| State change | Once X is visible, Y becomes inspectable. |

If you can supply the connective from what's already on the page, the structure is
earning its place. If you have to invent the link, the syntax was empty. Write the
relation out instead of implying it with rhythm.

## False-positive restraint

This matters as much as the detectors. Applied blindly, these rules strip real
writing of force and make it worse. **A detector hit is a hypothesis. Confirm it
before you act.**

Keep the flagged element when the same sentence or its neighbors supply what earns it:

- **Keep a "high-risk" word** when a concrete property, metric, or consequence sits
  right beside it ("robust" is fine in an engineering spec that states the load it
  survives).
- **Keep an X-not-Y contrast** when both sides were evidenced earlier in the text.
  That's earned antithesis, not a reflex. Cap it at one per piece regardless: three
  "not-X-but-Y" contrasts in one piece read as scaffolding, not substance.
- **Keep a triad** when all three items carry distinct, named weight.
- **Keep hedged symmetry** when it marks a real branch with different downstream behavior.
- **Keep "serves as" / "represents"** when the verb does concrete enumeration work
  ("The retry policy serves three failure modes: timeout, oversized payload, outage.").

When you keep something a rule flagged, say why in one line. Don't quietly ignore
the rule and don't mechanically obey it.

## Critique output format

When reviewing text (not drafting your own), return findings like this:

```
Verdict: keep / revise / ask-author / reject
Slop tells: [specific detector hits, quoted]
Missing specificity: [what concrete detail was omitted]
Inflated claim: [what prestige abstraction replaced a mechanism]
Empty structure: [what relation is implied but not stated]
Rewrite: [the exact new sentence(s)]
Rewrite check: [does the rewrite reuse any banned pattern? confirm it passes its own detectors]
```

Use `ask-author` when a fix needs a fact you don't have: a real number, a real
name, the actual cause. Never invent specifics to satisfy the "be concrete" rule.
Inventing facts is worse slop than vagueness.

## Scoring (optional gate)

Rate the text 1-10 on each, sum to 50. Below 35 means revise.

| Dimension | Question |
|---|---|
| Directness | States things, or announces and clears its throat? |
| Rhythm | Varied sentence and paragraph lengths, or metronomic? |
| Concreteness | Named actors, mechanisms, numbers, or prestige abstractions? |
| Authenticity | Sounds like one human, or a careful committee? |
| Density | Anything cuttable still in it? |

## Market and finance content (domain pass)

For market notes, briefs, and data recaps, run these on top of the general pass. This is where the slop recurs most in market writing.

- **Kill significance inflation of scheduled events.** A scheduled data release (CPI, PCE, NFP, an ISM print) is not a market-deciding event. Cut phrasings that dramatize it: "puts a rate hike back on the table," "sets the direction," "is the pivot," "the key event," "what scenario plays out if it goes hot vs cold." State what the number was and the one thing it changes, then stop. If the source prompt or template is demanding the drama (a "hot vs cold scenario" instruction), fix it at the prompt, not just the output.
- **No institutional-research tone.** It should read like a trader on a live call, not a sell-side desk. Cut textbook framing, cross-asset-signal scaffolding, and formula "Bottom line" anchors used as a template. If it sounds like an institutional research note, it failed.
- **No conditional-hedge endings.** A Bottom line cannot end on "if X holds," "as long as Y," "provided Z." Commit to the read, then put the invalidation on its own line ("What flips it: ...") instead of tacking a hedge onto the conclusion.
- **Avoid the "X story" frame.** "This is a semis story more than a broad tech story," "it's a rates story," "a positioning story." Framing a move as a "story" hides what moved. Say what moved and why instead: "Semis led the drop; the rest of tech was roughly flat." (Still working out the cleanest replacement, so flag it rather than force a fix.)
- **No certainty on market outcomes.** Ban directional certainty: "will," "is going to," "guaranteed," "definitely," "clearly headed," "bound to." Markets are probabilistic. Use "likely," "tends to," "usually," or the actual odds ("markets price about 69% odds of a hold"). State the read with confidence; never state the outcome as fixed. This extends the lazy-absolutes ban (always/never) to direction, not just superlatives.

## The fast checklist

When you only have time for a quick pass, check these twenty:

1. Empty adverbs? Kill them.
2. Passive voice? Find the actor.
3. Inanimate thing doing a human verb? Name the person.
4. Throat-clearing opener? Cut to the point.
5. "Not X, it's Y" contrast? State Y directly.
6. Three sentences the same length? Break one.
7. Em dash anywhere? Remove it. No exceptions.
8. Rule-of-three triad on a reflex? Use two.
9. Vague declarative ("the implications are significant")? Name the implication.
10. Narrator-from-a-distance ("Nobody designed this")? Put the reader in the scene.
11. Tidy closing aphorism? End on a specific detail instead.
12. Paragraph ending on a short weighted line with no new fact? Cut it.
13. Two sentences in a paragraph built on the same template? Rebuild one.
14. Three nouns stacked together? Find the missing verb.
15. Would you say this sentence out loud on a call? If no, rewrite it as speech.
16. Does `while` stage two matched clauses as a contrast, or hang a trailing clause off
    the last comma? State the mechanism directly or cut the clause.
17. Do three bullets share a comma skeleton or `-ing` tail? Rebuild their sentence forms.
18. Emoji as bullets or decoration? Delete them; let the claim carry itself.
19. Explaining something this reader already knows? Cut it and spend the line on the read.
20. Same thing named three different ways? Pick the clear word and repeat it.

---

## Structural Patterns

Word lists catch slop vocabulary. These catch slop *shape*: the sentence and
document structures models default to. Each entry has a detector, why it reads as
machine output, and the fix. Read [False-positive restraint](#false-positive-restraint)
above for the restraint that governs all of them.

---

### Sentence-level

#### 1. X-not-Y reversal
The single most common AI tell. Hunt it hardest.

Detector, any of:
```
Not because X. Because Y.
Not X, but Y.
It isn't X. It's Y.
The answer isn't X. It's Y.
The question isn't X. It's Y.
It feels like X. It's actually Y.
stops being X and starts being Y
not just X but also Y
```
Soft comparative variants count too. These hide the same reversal behind a
comparison instead of a negation, and they read just as badly:
```
X more than Y            ("a semis story more than a broad tech story")
reads more as X than Y   ("reads more as high beta chop than a real breakdown")
not really X so much as Y ("not really a broad red day so much as a rotation day")
likely X rather than Y   ("it's likely a pause rather than a top")
in ways that Y can't     ("it compounds in ways acquisition can't")
less X than Y
```
Why it's slop: the negation or comparison is a runway the reader doesn't need. It
manufactures a reversal where a plain claim would do.

Fix: state Y as a plain sentence. Name what the market actually did and why. "The
problem is Y." Drop the negation and the "more than / rather than" scaffolding
entirely.

Keep when: both sides were genuinely evidenced earlier in the piece (earned antithesis).

#### 2. Stacked listing (negative or parallel anaphora)
Detector: negation form `Not a X. Not a Y. A Z.` / `It wasn't X. It wasn't Y. It was Z.`,
or the positive-anaphora form where consecutive sentences share the same opening word and
structure: `Higher revenue. Higher margins. Higher retention.` / `More speed. More reach.
More leverage.`

Why it's slop: dramatic buildup through stacked repetition, whether the repeated frame is
a negation or a parallel opener.

Fix: state the payload as one sentence. "Revenue, margins, and retention all rose" beats
three staccato fragments. Skip the runway.

#### 3. Setup-and-resolution
Detector: a negated clause followed by a "the real / the actual / instead / it's"
turn. "This isn't about money. It's about respect."

Why it's slop: a rhetorical tic that pretends to reveal depth.

Fix: state the point directly.

#### 4. Dramatic fragmentation
Detector: `[Noun]. That's it. That's the [thing].` / `X. And Y. And Z.` /
`This unlocks something. [Word].`

Why it's slop: performative simplicity, manufactured profundity.

Fix: complete sentences. Trust the content over the presentation.

#### 5. Pithy fragment pivots
Detector: short sentence (≤6 words) hinging on a pivot conjunction, like "Simple,
but powerful." or "Small, yet mighty."

Fix: rewrite as a plain sentence with the actual claim, or cut if it adds no detail.

#### 6. Rhetorical setups, rhetorical questions, and pre-frames
Detector: `What if [reframe]?` / "Here's what I mean:" / "Think about it:" /
"And that's okay." / any rhetorical question used as a section opener.

Also the pre-frame: a sentence placed before the claim whose only job is to tell the
reader how impressed to be. "Here's the part most people miss." / "This is where it
gets interesting." / "Pay attention to this next bit." / "And this is the key."

Why it's slop: Socratic posturing and self-granted permission. Announces a point
instead of making it. The pre-frame is worse than the rhetorical question because it
spends a sentence rating the insight instead of delivering it, and it's usually
attached to something ordinary.

Fix: make the claim. Let the reader draw the conclusion. Rhetorical questions are a
particularly strong tell. Convert them to statements. Delete pre-frames outright: if
the next line is genuinely the interesting part, it does not need an usher.

#### 7. Hedged symmetry and contrastive `while`
Detector: "Whether you're a beginner or an expert..." / "While X matters, Y is also
important" / "X powers A and B, while Y determines C and D." Also the trailing form: a
sentence with two or three comma breaks whose last clause opens with `while` ("Rates
held at 4.25%, the dollar firmed, while gold slipped to $4,090.").

Why it's slop: it uses `while` to stage two matched clauses as a polished contrast. The
relationship sounds meaningful even when the sentence never explains how the two facts
connect. The hedged form also refuses to commit to a reader or position. In the trailing
form the sentence had already finished its work, and `while` bolts on one more fact to
extend the rhythm. Human writers put that fact in its own sentence or leave it out.

Fix: state the controlling mechanism directly. If both facts matter independently, use
separate sentences and explain each consequence. For a trailing clause, cut it or promote
it to its own sentence that says why the fact is there. Keep `while` for actual
simultaneity or when the evidence supports a real tension with different downstream
effects. Pick one reader and name one tradeoff in the hedged-reader form.

#### 8. Em dashes
Detector: any em dash (`—`) at all, and any en dash (`–`) used as a sentence break.
The worst form stacks several in one sentence for rhythm: a phrase, then a dash,
then "really fast," then another dash, then "and reliable," then another dash.

Why it's slop: it's one of the strongest tells there is. Decorative cadence with no
structural job. This skill bans it outright rather than rationing it.

Fix: zero em dashes. Recast each as a comma, period, colon, or parentheses. Hyphens
in compound words are fine.

#### 9. Mid-sentence keyword bolding
Detector: `**short phrase**` (≤5 words) bolded inside running prose, not a heading
or list label.

Fix: drop the bold. Use plain prose. Reserve bold for genuine labels.

#### 9A. Emoji as decoration
Detector: emoji used as bullet markers, one opening every line of a list, or dropped
beside a noun to supply the enthusiasm the sentence didn't earn (rocket on a number
that went up, chart on anything quantitative, checkmark on every item).

Why it's slop: it's performed enthusiasm in a glyph. The emoji is doing the emphasis
work the sentence should be doing, and a column of them reads as a template rather
than as someone typing.

Fix: delete them and let the claim carry itself. A functional emoji is fine: a Slack
reaction, one marker that genuinely distinguishes a section a reader scans for. The
tell is repetition and decoration, not the character itself.

---

### Voice and agency

#### 10. False agency
Detector: an inanimate subject performing a human action.
```
the decision emerges          the data tells us
the culture shifts            the market rewards
a complaint becomes a fix     the conversation moves toward
a bet lives or dies
```
Why it's slop: it dodges naming who actually did the thing.

Fix: name the human. "The team fixed it that week" beats "a complaint becomes a fix."
If no specific person fits, use "you" to put the reader in the seat.

#### 11. Narrator-from-a-distance
Detector: "Nobody designed this." / "This happens because..." / "People tend to..." /
"This is why..."

Why it's slop: a disembodied lecturer floating above the scene.

Fix: put the reader in the room. "You don't sit down one day and decide to..." beats
"Nobody designed this."

#### 12. Passive voice that hides the actor
Detector: "was created," "it is believed," "mistakes were made," "the decision was reached."

Fix: name who created it, believes it, made the mistake, decided.

#### 13. Copula displacement
Detector: `serves as`, `stands as`, `represents`, `marks`, `features` standing in
for plain `is/are`. "The dashboard serves as a central hub."

Fix: use `is`, or name what it concretely does. Keep the fancy verb only when it
does real enumeration work ("serves three failure modes: timeout, payload, outage").

#### 14. Copula chains
Detector: more than ~half of sentences in a passage opening with is/are/was/were in
the first few words.

Fix: use active verbs; restructure to vary the subject-verb pattern.

---

### Rhythm and density

#### 15. Rule of three
Detector: `X, Y, and Z` triads and stacked three-item lists used on reflex.

Fix: use two items, or one, or rewrite as prose. Keep three only when each item
carries distinct, named weight.

#### 16. Uniform sentence rhythm
Detector: three or more consecutive sentences of near-equal length; low variance
across the passage.

Fix: add one much shorter or much longer sentence. Aim for a 3x spread between the
shortest and longest sentence.

#### 16A. Repeated bullet syntax and comma hinges
Detector: three or more bullets share the same punctuation skeleton or grammatical
template, even when their subjects differ. Common forms:
```
[Label]: [fact], [second clause], [conclusion].
[Fact], showing/reinforcing/making/creating/suggesting [implication].
[Fact], [independent clause], [independent clause].
```

Why it's slop: the model fills the same sentence mold with different facts. Each bullet
may be understandable alone, but the repeated comma placement and clause order make the
slide sound generated when read aloud. Multiple independent clauses joined by commas
also hide the logical relationship between them.

Fix: compare the punctuation skeleton across the whole slide. Rewrite the relationship,
not just the transition word. Use a direct sentence, an explicit causal clause, two
sentences, or separate bullets. Do not create variety with fragments or cosmetic synonym
swaps.

#### 16B. Synonym cycling
Detector: the same thing referred to by a rotating set of near-synonyms across a
passage. "The agent reviews the draft. The assistant scores the piece. The tool
suggests fixes." Three names, one subject.

Why it's slop: the model rotates terms to fake variety, and the reader has to work
out whether the agent, the assistant, and the tool are one thing or three. Humans
repeat the clear word.

Fix: pick the one right word and repeat it. "The agent reviews the draft, scores
it, and suggests fixes." Vary sentence shape for rhythm, never the noun.

#### 17. Uniform paragraph rhythm
Detector: body paragraphs all roughly the same size.

Fix: mix short punchy paragraphs with longer developed ones.

#### 18. Extreme sentences
Detector: a single sentence over ~140 words.

Fix: break it into shorter sentences.

#### 19. Listicle scaffolding
Detector, any of:
- Three or more consecutive `**Bold header:**` blocks.
- Over ~40% of lines are bullets.
- Runs of three or more bullets each starting with a bold term.
- Three or more blockquotes pulled out of the prose.
- Four or more `---` horizontal-rule dividers.

Why it's slop: machine-generated structure imposed on content that should be prose.

Fix: write prose. Integrate the claims into sentences. Use headers for sections;
dividers are a crutch.

---

### Closing

#### 20. Tidy closing aphorism
Detector: a final sentence matching any of:
```
starts with "Sometimes..."
"isn't X, it's Y" flip
"The real / true / biggest / most important X is Y"
"In the end" / "Ultimately" / "At the end of the day"
collective "we bring / carry / create / build / choose"
"That's the X" wrap-up
"It (all) comes down to" / "It boils down to"
comparative wrap: "The worst X do Y. The best do Z." / "Bad X does A. Great X does B."
```
Why it's slop: the strongest ending tell. Wraps the piece in a bow it didn't earn.

Fix: end on a specific detail, a fragment, or just stop. Return to the concrete thing
the piece was actually about and name what changed.

---

### Specificity

#### 21. Vague declaratives
Detector: "The implications are significant." / "The reasons are structural." /
"The stakes are high." / "This is the deepest problem."

Fix: name the specific implication, reason, or stake. If you can't name it, cut the
sentence. Don't invent a fact to fill the gap. That's worse than vagueness.

#### 22. Unsupported precision
Detector: a precise-sounding number with no source. "47% faster page loads."

Fix: state the measurement: on which pages, for which users, against what baseline.
Or remove the false precision. Ask the author if you don't have the real number.

---

### Openers and experience claims

#### 23. Formula openers ("Most..." / "The [noun] who...")
Detector: a sentence, usually opening a paragraph, that begins with `Most people...`,
`Most traders...`, `Most founders...`, or `The [role] who...` ("The traders who win,"
"The founders who make it"). Both set up a sweeping claim the piece then "reveals."

Why it's slop: a template hook. It promises a contrarian insight and forces a
generalization about a group the writer never actually surveyed.

Fix: drop the group frame and state the specific claim. "Position size matters more than
entry price" beats "Most traders obsess over entries when position size matters more."

The forced negative hook is the same template in the imperative: `Stop doing X.` /
`You're doing X wrong.` / `Nobody is talking about X.` / `X is killing your returns.`
It manufactures an error to correct so the piece has something to push against. Same
fix: cut the accusation and open on the claim itself. Keep it only when you can name
who is actually doing the wrong thing and what it cost them.

#### 24. Observational authority claims
Detector: vague, unfalsifiable experience-flexing. `I've seen this play out.` /
`I see this constantly.` / `Time and again.` / `In my experience.` / `Every time I...`

Why it's slop: it claims authority from unnamed repeated observation instead of showing
one concrete case. Nothing on the page backs it.

Fix: replace with the single real instance. "In October I moved most of the book from
crypto to equities and the crypto side went nowhere for months" beats "I've seen this
play out." If you don't have the instance, cut the claim.

---

### Audience calibration

#### 25. Over-explaining what the audience already knows
Detector: a sentence that defines a term, restates the premise, or walks through a
step the reader of this specific piece cannot fail to know. In market writing: saying
what CPI stands for to an audience that trades it, re-explaining that rate cuts are
stimulative, restating the question just asked before answering it.

Why it's slop: it's the most reliable tell that nobody decided who was reading. A
model with no audience model hedges by explaining everything, which reads as padding
to the expert and as filler to everyone. It also crowds out the sentence that would
have carried a real insight.

Fix: name the reader, then cut every line they already have. For a live market call the
reader already knows the mechanism, so the value is the read on it. Delete the
definition and spend the line on what it means for positioning. When a term genuinely
needs defining, define it in the clause where it's used rather than in its own
sentence.

---

## Banned Words and Phrases

The full merged dictionary. Two tiers:

- **Banned by default**: cut on sight. These phrases carry no information; they're
  scaffolding. The only exception is quoting them as examples (like this file does).
- **Review on sight**: high-risk words that are fine when a concrete property,
  metric, or consequence sits right beside them. Cut or replace when they stand alone.

Read [False-positive restraint](#false-positive-restraint) above for how to apply
these without stripping real writing.

---

### Tier 1: Banned by default

#### Throat-clearing openers
Cut the opener, state the point.

```
Here's the thing
Here's what / Here's this / Here's that / Here's why
Here's what I find interesting
Here's the problem though
The uncomfortable truth is
It turns out
The real X is
Let me be clear
The truth is,
I'll say it again:
I'm going to be honest
I want to explore
Can we talk about
At its core
In today's rapidly evolving landscape
In today's fast-paced world
In a world where
In the realm of
When it comes to
Without further ado
```

#### Filler and setup phrases
```
It's worth noting that
It's important to note that
A testament to
This is where X comes in
This is exactly
Let's break this down
Let's dive in / Let's dive into
What makes this work is
You might be wondering
The obvious question is
No discussion would be complete without
At the end of the day
The reality is
```

#### Emphasis crutches
Delete. The sentence should land without being told it lands.
```
Full stop.
Period.
Let that sink in.
This matters because
Here's why that matters
Make no mistake
```

#### Contrast scaffolding
Ban the pattern, not the word `while` itself.
```
X powers A and B, while Y determines C and D
X enables A, while Y controls B
X creates the opportunity, while Y decides the outcome
```
The trailing form is the one that survives most edits. A long sentence takes two or
three comma breaks and the final clause opens with `while`:
```
Rates held at 4.25%, the dollar firmed, while gold slipped to $4,090
Earnings beat, guidance held, while the stock sold off anyway
```
Grep every draft for `, while` and justify each hit. Use `while` for actual timing or
supported tension. When it only joins two polished, matched clauses, state the
controlling mechanism directly or separate the facts. When it hangs a fact off the end
of a finished sentence, cut the clause or give it a sentence of its own.

Also flag repeated comma-hinge endings across a slide. These words are not banned on
their own; the repeated template is:
```
, showing
, reinforcing
, making
, creating
, suggesting
```
If several bullets use this shape, rebuild the sentences instead of swapping one hinge
word for another.

#### Meta-commentary and structure narration
The piece should move, not announce its own shape.
```
Let me walk you through
In this section, we'll
In this post we'll explore
In this article we'll
As we'll see
The rest of this essay explains
But that's another post
Hint:
Plot twist: / Spoiler:
You already know this, but
X is a feature, not a bug
```

#### Assistant-menu phrases
Dead giveaways of chat-model output in authored prose.
```
I hope this helps
Would you like me to
Would you prefer
Shall I
Let me know if
Feel free to
Don't hesitate to
If you'd like I can / If you want I can
I can adapt this / I can also / I can make this
Here are a few options / Here are some options
As I mentioned / As mentioned earlier
Great question / That's a great question
```

#### Conclusion clichés
End on a concrete detail, not a tidy generalization.
```
In conclusion
In summary
Overall
Ultimately
At the end of the day
Sometimes it's not about X, it's about Y
That's the real lesson
It all comes down to / It boils down to
Looking ahead, X will play an increasingly pivotal role
Despite ongoing challenges, X continues to thrive
```

#### False-narrativity announcements
```
Everything changed
Something shifted
Then something interesting happened
This is where things get interesting
That's when everything changed
The answer? It's simpler than you think
This unlocks something
```

#### Weasel phrases
Cite a source or own the claim.
```
Studies show
Research suggests
Experts suggest
Some critics argue
Some argue
Many believe
It is widely believed
```

#### Experience-flex claims
Unfalsifiable authority from unnamed repeated observation. Replace with one real instance
or cut.
```
I've seen this play out
I see this constantly / I see this all the time
Time and again
In my experience
Every time I / Whenever I
Trust me, I've
```

#### AI self-disclosure (instant fail)
```
As an AI
As a language model
I'm just an AI
I don't have personal
I cannot browse
As of my last knowledge cutoff
Up to my last training
```

#### Template placeholders (never ship these)
```
[insert ...]
[describe ...]
[your ... here]
[url ...]
[TODO ...]
```

#### Punctuation: the em dash and punctuation en dash
The em dash (`—`) is one of the strongest AI tells. Banned outright, no earned
exceptions. The en dash (`–`) used as a sentence break is banned for the same reason.
Recast as a comma, period, colon, or parentheses. Hyphens in compound words
(`high-risk`, `X-not-Y`) are fine.

#### Market and finance jargon (domain bans)
From real edits on market briefs and slides. These signal sell-side scaffolding
or manufactured drama, not a read. Cut on sight in market content.
```
late-stage
late-cycle (anything)
defensively (in a positioning context)
cross-currents
patient capital
critical juncture
asymmetric opportunity
textbook (as framing: "textbook setup," "textbook rotation")
the tape / risk-on tape / risk-off tape (say "the market" or name the actual price action)
puts a rate hike back on the table
sets the direction
is the pivot
what scenario plays out if it goes hot vs cold
will (as a market-direction claim: "stocks will rally")
is going to / is headed (directional certainty)
guaranteed
definitely
clearly headed / bound to
```
(`nexus` is already flagged in Tier 2. Endings: a Bottom line must not close on a
conditional hedge, "if X holds," "as long as Y." Commit to the read; see
[Market and finance content](#market-and-finance-content-domain-pass) above.)

---

### Tier 2: Review on sight

These words aren't banned. They're flagged because models reach for them to *sound*
substantive without *being* substantive. Keep one only when the sentence names the
concrete property, metric, or consequence behind it. Otherwise cut it or replace it
with the named mechanism.

#### Inflated adjectives
```
crucial          paramount        seamless         holistic
multifaceted     meticulous       profound         comprehensive
invaluable       notable          noteworthy       game-changing
groundbreaking   revolutionary    pioneering       visionary
formidable       quintessential   unparalleled     stunning
breathtaking     captivating      nestled          robust
innovative       cutting-edge     impactful        foundational
actionable       collaborative    societal         impeccable
pivotal          transformative
```
Engineering note: `robust` and `seamless` are legitimate when the text states the
load survived or the failure mode removed. Cut them when they're decoration.

#### Inflated verbs
Replace with the specific action, result, or evidence.
```
delve / delves / delved / delving
leverage         utilize          embark           embrace
elevate          foster           harness          unleash
unlock           orchestrate      streamline       transcend
navigate         underscore       showcase         highlight
emphasize        encompass        facilitate       reshape
reflect          bolster          garner           ensuring
```

#### Inflated nouns
System nouns (ecosystem, landscape, nexus, realm, spectrum, symphony, tapestry) →
name the concrete system or group. Timeline nouns (journey, narrative, odyssey,
trajectory) → name the actual period, step, or change.
```
landscape        tapestry         journey          paradigm
testament        trajectory       nexus            symphony
spectrum         odyssey          pinnacle         realm
intricacies      ecosystem        authenticity     narrative
perseverance
```

#### Hedge words and empty intensifiers
Cut and start directly. They signal emphasis without adding information.
```
significantly    interestingly    remarkably       surprisingly
fascinatingly    subtly           really           just
literally        genuinely        honestly         simply
actually         deeply           truly            fundamentally
inherently       inevitably       importantly      crucially
```

#### Business jargon and plain replacements
| Avoid | Use |
|---|---|
| navigate (challenges) | handle, address |
| unpack (analysis) | explain, examine |
| lean into | accept, commit to |
| landscape (context) | situation, field |
| game-changer | significant, important |
| double down | commit, increase |
| deep dive | analysis, examination |
| take a step back | reconsider |
| moving forward | next, from now |
| circle back | return to, revisit |
| on the same page | aligned, agreed |

#### Lazy absolutes
False authority. Use specifics instead of sweeping claims.
```
every    always    never    everyone    everybody    nobody
```

---

## Before / After

Worked rewrites showing the rules from [The editing pass](#the-editing-pass) applied
together.
Each one names which tells were fixed.

---

### 1. Throat-clearing + X-not-Y + emphasis crutch

**Before**
> Here's the thing: building products is hard. Not because the technology is
> complex. Because people are complex. Let that sink in.

**After**
> Building products is hard. The technology is manageable. People aren't.

Fixed: opener cut, X-not-Y reversal removed, "let that sink in" deleted.

---

### 2. Filler + hedging + self-granted permission

**Before**
> It turns out that most teams struggle with alignment. The uncomfortable truth is
> that nobody wants to admit they're confused. And that's okay.

**After**
> Teams struggle with alignment. Nobody admits they're confused.

Fixed: "it turns out" and "the uncomfortable truth is" cut, "most" hedge dropped,
permission-granting ending removed.

---

### 3. Business jargon stack

**Before**
> In today's fast-paced landscape, we need to lean into discomfort and navigate
> uncertainty with clarity. This matters because your competition isn't waiting.

**After**
> Move faster. Your competition is.

Fixed: jargon eliminated, "this matters because" cut, claim compressed to its core.

---

### 4. Dramatic fragmentation

**Before**
> Speed. Quality. Cost. You can only pick two. That's it. That's the tradeoff.

**After**
> Speed, quality, cost: pick two.

Fixed: staccato fragments and "that's it / that's the tradeoff" performative closer removed.

---

### 5. Rhetorical setup + Socratic posturing

**Before**
> What if I told you that the best teams don't optimize for productivity? Here's
> what I mean: they optimize for learning. Think about it.

**After**
> The best teams optimize for learning, not productivity.

Fixed: rhetorical question, "here's what I mean," and "think about it" all cut.

---

### 6. Inflated importance → named mechanism

**Before**
> This underscores the importance of durable execution, a truly transformative
> paradigm for building robust systems.

**After**
> Durable execution lets a workflow fail on step 4, retry only that step, and keep
> the outputs from steps 1 through 3.

Fixed: "underscores the importance," "transformative paradigm," "robust" replaced
with the concrete behavior. This is the core move: importance is now obvious
because the mechanism is on the page.

---

### 7. Copula displacement + testament

**Before**
> The dashboard serves as the central hub for user activity and stands as a
> testament to the platform's capabilities.

**After**
> The dashboard shows what users did in the last hour and whether they hit errors.

Fixed: "serves as" and "stands as a testament" replaced with what the thing actually does.

---

### 8. False agency

**Before**
> Over the next quarter, a culture of ownership emerged and the data began telling
> a clearer story.

**After**
> Over the next quarter the team started fixing bugs without being assigned them,
> and the error rate dropped from 4% to under 1%.

Fixed: "a culture emerged" and "the data began telling a story" replaced with people
doing things and a real number.

---

### 9. Hedged symmetry → committed tradeoff

**Before**
> Whether you're a beginner or an expert, our framework scales to your needs. While
> simplicity matters, power is also important.

**After**
> Beginners ship with the defaults in minutes. Advanced users can tune every
> hyperparameter, at the cost of more configuration.

Fixed: hedged symmetry replaced with two specific readers and the real tradeoff named.

---

### 10. Em dashes

**Before** (a sentence chaining five em-dash asides for rhythm: "fast," then an
aside "really fast," then "and reliable," then "at scale," then "with a clean API,"
then "that just works")

**After**
> The system handles 100k queries per second at under 50ms p99 latency. The API
> takes three lines to call.

Fixed: every em dash removed, vague claims replaced with measurements.

---

### 11. Tidy closing aphorism → concrete ending

**Before**
> Despite ongoing challenges, the team continues to thrive in an evolving landscape.
> Looking ahead, the platform will play an increasingly pivotal role. Because at the
> end of the day, it's not about the tools. It's about the people.

**After**
> The system now retries individual steps instead of re-running the whole workflow.
> Next quarter we add checkpoint pinning so you can jump to the exact frame you want
> to debug.

Fixed: every conclusion cliché and the closing aphorism replaced with what shipped
and what's next.

---

### 12. Borrowed staccato → stated relation

**Before**
> We instrumented the pipeline. We tightened the rubric. We shipped a new judge.

**After**
> We instrumented the pipeline so we could measure before and after. That
> measurement let us tighten the rubric. The tighter rubric let us ship a judge the
> first eval loop couldn't game.

Fixed: three rhythm-matched fragments rewritten with the causal relations stated
(connective test applied).

---

## Sources
Merged and reconciled from three open-source projects (all MIT), plus one pattern from a fourth (below):
- [adewale/anti-slop-writing](https://github.com/adewale/anti-slop-writing): mechanism-over-importance doctrine, flatten/connective tests, false-positive restraint
- [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop): active-voice rules, structural anti-patterns, the quick checklist, the before/after examples, and the jargon replacement table
- [eric-tramel/slop-guard](https://github.com/eric-tramel/slop-guard): the exhaustive word/phrase dictionaries and density thresholds

Later additions, with where they came from:

- 2026-09-14, Sam Gaudet (@sam.gaudet), ["17 signs you used AI in your content"](https://www.instagram.com/reel/DdOy7Y_SFiE/)
  (Instagram reel): a 17-item list of tells. Twelve were already covered. The four that weren't
  became #6's pre-frames, #9A emoji as decoration, #23's forced negative hook, and
  #25 over-explaining what the audience already knows, plus the texture note under
  "Anchoring to a target voice". The reel's "no typos" item is deliberately NOT a
  rule: the real tell is uniform formal register, and "add typos" would be actively
  wrong for client-facing work.

- 2026-10-05, [petergyang/no-ai-slop](https://github.com/petergyang/no-ai-slop) (MIT):
  compared its full rule set against this file; one pattern was new and became #16B
  synonym cycling. Its other candidates (portability test, colon reveals) were reviewed
  and left out for now; its 1-2 em dash allowance was rejected because this file bans
  them outright on purpose.

Third-party license notices for these sources are in [LICENSES/](LICENSES/).
