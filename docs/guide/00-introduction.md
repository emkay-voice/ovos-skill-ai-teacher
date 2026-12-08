# Emkay's AI Teacher {.title}

*A guide for teachers, pedagogues and parents – what it does, how it teaches, and how to use it in class.*

Emkay is a voice assistant with a face – built on OpenVoiceOS, the open-source voice platform – that runs in a web browser on a tablet, a phone or a computer. Its AI Teacher teaches how artificial intelligence works, how to be safe and private online, and how to check what you read – **with Emkay itself as the textbook**. Emkay is open source and runs on the device, so everything the teacher explains can be shown live on the machine the child is talking to: what it heard, what it guessed, how sure it was, what left the house, and the code that answered.

Most of this guide – every topic, its questions, the right answers, what the teacher explains, the worksheets and the curriculum map – is **generated from the teacher itself** by `tools/make_guide.py`. When the teacher changes, the guide is made again. What you read is what it does.

## What it is

- **Three tracks, four levels each.** *How AI works* (from "how does Emkay hear me?" to embeddings, language models and OpenVoiceOS' architecture), *Privacy and life online* (from "what is private?" to GDPR, threat models and keeping the family safe) and *Information and knowledge* (from "is everything online true?" to fact-checking in practice).
- **From kindergarten to adults.** Level 1 is for about 6–9, level 2 for 10–13, level 3 for 13–16, level 4 for adults and developers.
- **Questions with a why.** Most topics are short yes-or-no questions – and after each one the teacher explains *why*. The why is the lesson; the yes or no is the hook.
- **Live, on the assistant itself.** "Guess what Emkay does": the child guesses whether Emkay understands a sentence, and the teacher asks Emkay's own pipeline. "Which sentence means the same?": Emkay's own embedding model measures it. "Which step tries first?": the facit is Emkay's own configuration. On Emkay the x-ray shows each step on the screen, the code behind it, and – from age 13 – the code followed line by line.
- **In 14 languages**: English and Danish written by hand, the others translated and open to correction.
- **On the device.** Progress is kept on the device; the teacher sends nothing anywhere.

## What it is not

- It is **not a replacement for a teacher.** It is a patient helper and a demonstration you can't get from a book: the assistant explaining itself.
- It is **not legal advice.** The rights and the law are explained in broad strokes, as a starting point.
- It does **not frighten.** The privacy track gives advice, not horror stories.
- It is **new** (alpha). Every question is checked by automated tests in all 14 languages, but it has not been tried in a classroom study yet. We would be glad of teachers who try it and tell us what is wrong.

## How this guide is built

1. *How a lesson goes.*
2. *The x-ray and the live demos* – what the child sees, and how to use it on a big screen.
3. *Lesson plans* – four ready plans, one per level, with discussion questions.
4. *The topics* – one page each, with every question, the answer and the teacher's explanation.
5. *The curriculum map*, grade by grade.
6. *Worksheets*, one per level, with the key.
7. *Privacy, languages, and how to try it.*
