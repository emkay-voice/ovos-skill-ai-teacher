# 9. Language models

*Track: How AI works · level 3 · grade 7 to grade 10 · say "let's learn about language models"*

> A language model writes one small piece at a time and picks what is likely to come next. That makes it clever – and sometimes confidently wrong.

Tokens, probabilities, temperature, the context window – and making things up.

**Levels:** *basic* from grade 8, *more* from grade 9

## The questions

The child answers yes or no; then the teacher explains – the *why* is the lesson. The first questions (●) come at the first level, all of them at the next.

| | Question | Answer | What the teacher says then |
|---|---|---|---|
| ● | Can a language model make up a source that doesn't exist – and sound sure about it? | **Yes** | Yes. It writes what sounds likely, not what it has checked. That's called hallucinating. |
| ● | Does a language model always know what happened today? | **No** | No. It only knows the texts it learned from, up to a certain date – unless it is given something newer. |
| ● | Does it give every possible next token a probability? | **Yes** | Yes. Then it picks one – usually a likely one – and does it all again. |
| ● | Is an answer that sounds very sure always true? | **No** | No. How sure it sounds says nothing about whether it's true. Check the important things. |
| ● | Does a language model read text in small pieces called tokens – often bits of words? | **Yes** | Yes. A long word can be several tokens. The model works with tokens, not letters. |
|  | Can you force a language model to answer only in a certain format, like a list of steps? | **Yes** | Yes. Then only the tokens that fit the format may be chosen. Emkay Blocks does that to make a plan. |
|  | Can a language model remember everything you ever wrote to it? | **No** | No. It only sees a certain amount of text at a time – its context window. What falls out, it doesn't see. |
|  | Can a setting called temperature make its answers more surprising – or more predictable? | **Yes** | Yes. Low temperature picks the most likely tokens; high temperature takes more chances. |
