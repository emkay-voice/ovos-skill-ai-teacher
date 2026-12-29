# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-ai-teacher/main/icon.png' card_color='#1E2735' width='50' height='50' style='vertical-align:bottom'/> AI Teacher

> **Alpha** – built and being tried out, not yet used day to day. It may
> still change a lot.

> **Not reviewed by professionals** – none of the texts have been read through
> by teachers or other professionals yet. Corrections are very welcome as an issue.

A patient teacher of artificial intelligence, privacy and checking sources,
with the assistant itself as the textbook. You see live how the
assistant hears you, guesses and answers. You learn what is private online
and why it pays to check where something comes from before you pass it on.
Made for [Emkay](https://github.com/emkay-voice/emkay), works on any
[OpenVoiceOS](https://openvoiceos.org).

It is built on [ovos-teacher-core](https://github.com/emkay-voice/ovos-teacher-core),
the shared library behind Emkay's teachers, like the
[maths teacher](https://github.com/emkay-voice/ovos-skill-math-teacher) and the
[reading teacher](https://github.com/emkay-voice/ovos-skill-reading-teacher).

[![Build](https://github.com/emkay-voice/ovos-skill-ai-teacher/actions/workflows/publish.yml/badge.svg)](https://github.com/emkay-voice/ovos-skill-ai-teacher/actions/workflows/publish.yml)

## Examples

- "How does Emkay hear me?", "hvordan hører Emkay mig?" – the live demo, then a lesson
- "What is private?", "hvad er privat?"
- "Is everything on the internet true?", "er alt på nettet sandt?"
- "Teach me about AI", "let's practise the wake word", "let's practise secrets"
- "Let's practise guessing what Emkay does", "let's practise passwords", "let's practise would you click"
- "AI quiz" – players take turns, each at their own level
- "Show me all the AI teacher examples"
- "It's Sofie's turn"
- During a lesson: "hint", "say it again", "I don't know", "stop"

Asked of the assistant at any time (OVOS common query), and answered from how
*this* assistant is set up right now – never from a fixed text:

- "Do you always listen?" – the wake word, whether it listens on after a
  question (hybrid), whether anything listens to the room, whether what is
  heard is kept
- "Do you send what I say to anyone?" – where speech is recognised: on the
  device, in the browser, in the house, or on a server it names. Also whether
  the answer's voice is made elsewhere, and whether the device is local only
- "Do you save what I say?", "how do you hear me?", "are you alive?"

Where there is an x-ray, the teacher then asks "shall I show you?" and opens
it on the question.

## Three tracks, level 1 (age 6–9)

| Track | Topics |
|---|---|
| **How AI works** | the four steps (sound → words → understanding → answer), the wake word, that the assistant guesses and isn't alive |
| **Privacy and life online** | what you may share with someone online you don't know, good and bad secrets, who is on the other side |
| **Information and knowledge** | is everything online true, shares don't make it truer, check who wrote it before you share, pictures can be made by a computer, an assistant can be wrong too |

## Level 2 (age 10–13)

| Track | Topics |
|---|---|
| **How AI works** | **guess what Emkay does** (below), how a machine learns from examples, sure isn't the same as right, data comes from people, a language model guesses **the next word** (and you guess with it) |
| **Privacy and life online** | **would you click?** – a message, a link, an app that wants something: yes or no, and why. Good passwords, your digital footprint, free apps, what an app wants access to |
| **Information and knowledge** | **ad, opinion or news?**, find who said it first, compare with independent sources, screenshots and old stories, who gains from you believing it, checking Emkay's own answer from Wikipedia |

Each question is followed by *why*, which is the actual lesson.

### Guess what Emkay does

"Does Emkay understand this: *wat tim is it*?" You guess – and the
assistant itself is the answer key. The teacher asks the real pipeline what it
would do with the sentence (ovos-core's `intent.service.intent.get`, which
matches without running any skill; the lesson's own conversation, stop, common
query and fallback are left out) and says how it went: *I just asked myself:
Padatious would have understood it, 81 percent sure, and the date time skill
would have answered.* Then why: a spelling mistake often works, another
language doesn't, half a sentence is too little. On an OpenVoiceOS that doesn't
answer, the expected answer is used.

On Emkay, "show me how you understood that" and **Show the code** in the x-ray
show the code that answered a sentence – the practical goal at the end of level
2.

## Level 3 (age 13–16)

| Track | Topics |
|---|---|
| **How AI works** | **which sentence means the same?** – embeddings: A, B or C, where the right one shares the meaning, not the words. Under the hood (spectrograms, Padatious as a small neural network, overfitting, phonemes, bigger isn't always better), language models (tokens, probabilities, hallucinations, temperature, the context window, constrained output) |
| **Privacy and life online** | tracking and profiles, feeds and filter bubbles, private browsing, local-only as a trade-off, your rights under the GDPR (access, erasure, consent, age limits, terms) |
| **Information and knowledge** | misinformation and deepfakes – cloned voices, AI-written news, bots, reverse image search, lateral reading, sources a language model made up |

On Emkay, "which sentence means the same?" is measured live: after the answer
the teacher asks Emkay's own m2v how alike it finds the three
(`ovos.xray.meaning`) – *I just measured it with my own m2v: A is 84 percent
alike …* – and when the model picks another one than the meaning says, the
teacher says that too: embeddings are good, but not perfect.

### Follow the code

From age 13, on an Emkay with x-ray depth 3, the live demo goes one step
further. The teacher turns on recording and asks you to ask something.
While Emkay answers, it records the chosen skill's own code, line by line (and
nothing else). Then the teacher tells what happened: *The date time skill
answered. Its code started in handle_query_time … it took 66 steps through 4 of
its functions … it answered you in line 745.* After that, the x-ray opens
**Follow the code**. There you step through the recording and watches
the variables change.

## Level 4 (adults and developers)

| Track | Topics |
|---|---|
| **How AI works** | **which step tries first?** – the facit is the assistant's own pipeline (`mycroft.conf`, intents → pipeline), so it is right on every OpenVoiceOS. OVOS' architecture (the messagebus, plugins, sessions, converse, matching without running), Emkay in the browser (Pyodide, ONNX Runtime, quantisation, WebGPU, the browser's cache), how you know it works (golden utterances, word error rate, every language, children's voices, the weak device) |
| **Privacy and life online** | privacy by design (data minimisation, local first, showing what leaves, off by default – and what it costs), threat models at home (default passwords, a network of their own, the router, location history), keeping the family safe (talking over watching, scam calls, a family code word against cloned voices, no shame) |
| **Information and knowledge** | fact-checking in practice (reverse image search, web archives, the first source, metadata as a clue, not proof), talking with family about what they share (ask where it comes from, check together, the feeling behind it) |

The grade ladder of ovos-teacher-core ends at grade 10, so level 4 is in
grade 10 until it has a step for adults
([ovos-teacher-core#22](https://github.com/emkay-voice/ovos-teacher-core/issues/22)).

## The live demo

On an assistant with an **x-ray** – Emkay shows how it understood a sentence,
step by step ([ovos-xray](https://github.com/emkay-voice/ovos-xray), `ovos.xray.*`) –
"how does Emkay hear me?" starts with the real thing:

1. The teacher explains the four steps, opens the x-ray and asks you to
   say something ("what time is it?").
2. The sentence goes through the assistant's real pipeline, not through the
   teacher. When the x-ray has it, the teacher talks about it: *I heard "what
   time is it". Padatious was 100 percent sure, so the date time skill
   answered. Nothing left the device.*
3. Then something that makes no sense ("blorp zorp"): *m2v guessed volume –
   but was only 57 percent sure. That wasn't enough.* The assistant guesses.
4. Then the lesson.

On any other OpenVoiceOS the lesson starts at once.

## For teachers and parents

[A guide for teachers and parents](https://github.com/emkay-voice/ovos-skill-ai-teacher/blob/main/docs/guide/README.md) ([PDF](https://github.com/emkay-voice/ovos-skill-ai-teacher/blob/main/docs/guide/emkay-ai-teacher-guide.pdf)): how a lesson goes, the x-ray and the live demos on a big screen, a lesson plan per level with discussion questions, every topic with its questions, answers and explanations, the curriculum map and a worksheet per level. Most of it is generated from the teacher itself (`tools/make_guide.py`).

## Settings

In the control panel: the learners and where each of them is, how many
questions a lesson has, whether a level the learner knows starts with one
done together, whether it is written on the screen, and whether the teacher
answers questions asked of the assistant.

## Without the control panel

The settings are in `~/.config/mycroft/skills/ovos-skill-ai-teacher.emkay-voice/settings.json`:

| Setting | Default | What it does |
|---|---|---|
| `practice_count` | `6` | Questions or problems per lesson, 3–20 |
| `explain` | `"normal"` | `"normal"`: a level the learner already knows starts with one done together. `"short"`: straight to practice |
| `answer_seconds` | `60` | How long the teacher waits for an answer before asking again, 20–300 seconds |
| `answer_questions` | `true` | Answer questions about the subject when they're asked of the assistant, before Wikipedia and others, and offer to show more |
| `show_board` | `true` | Write on the screen while the teacher talks |
| `demo_pause` | `2` | "Show me all the examples": the pause between them, in seconds |
| `learners_file` | not set | Another file for the learners and their progress than the one all the teachers share |

For example, shorter lessons, and more time to think:

```json
{
  "practice_count": 4,
  "answer_seconds": 120
}
```

OpenVoiceOS makes the file the first time the skill runs: add your lines inside its `{ }` and keep
the rest. Changes work from the next lesson; restart OpenVoiceOS after changing `learners_file`.

## Languages

All 14 Emkay languages: English, Danish, German, Swedish, Norwegian, Dutch, French,
Spanish, Italian, Portuguese (Portugal and Brazil), Catalan, Galician and Basque.

English and Danish are written by hand. The other languages are machine translated
and kept in `tools/translations/<lang>.py`; `python tools/translations.py` writes them
into `locale/` and checks that every language has the same files and the same
`{fields}` as English. Corrections are very welcome – either in those files or in
[OVOS Localize](https://openvoiceos.github.io/ovos-localize/).

## Category
**Education**

## Tags
#education #ai #privacy #online-safety #teacher #family

## Questions and ideas

Ask, share an idea or show what you made in [Teachers](https://github.com/orgs/emkay-voice/discussions/categories/teachers) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-ai-teacher/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
