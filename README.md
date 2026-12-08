# <img src='icon.png' card_color='#1E2735' width='50' height='50' style='vertical-align:bottom'/> AI Teacher

> **Concept** – an idea being tried out: built, but not yet used day to day.
> It may change a lot, or be dropped. Not in the Emkay store yet.

A patient teacher of artificial intelligence, privacy and checking sources,
with the assistant itself as the textbook. Children see live how the
assistant hears them, guesses and answers. They learn what is private online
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
- "AI quiz" – children take turns, each at their own level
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

Each question is followed by *why*, which is the actual lesson. The levels
after this one (how a machine learns, embeddings, language models, data
collection, checking sources and deepfakes …) are in the plan.

## The live demo

On an assistant with an **x-ray** – Emkay shows how it understood a sentence,
step by step (`emkay.xray.*`, [docs/xray.md](https://github.com/emkay-voice/emkay/blob/main/docs/xray.md)) –
"how does Emkay hear me?" starts with the real thing:

1. The teacher explains the four steps, opens the x-ray and asks the child to
   say something ("what time is it?").
2. The sentence goes through the assistant's real pipeline, not through the
   teacher. When the x-ray has it, the teacher talks about it: *I heard "what
   time is it". Padatious was 100 percent sure, so the date time skill
   answered. Nothing left the device.*
3. Then something that makes no sense ("blorp zorp"): *m2v guessed volume –
   but was only 57 percent sure. That wasn't enough.* The assistant guesses.
4. Then the lesson.

On any other OpenVoiceOS the lesson starts at once.

## Settings

In the control panel: the learners and where each of them is, how many
questions a lesson has, whether a level the learner knows starts with one
done together, whether it is written on the screen, and whether the teacher
answers questions asked of the assistant.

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
#education #ai #privacy #online-safety #teacher #kids

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
