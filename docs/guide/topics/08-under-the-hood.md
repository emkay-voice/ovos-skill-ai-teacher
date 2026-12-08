# 8. Under the hood

*Track: How AI works · level 3 · grade 7 to grade 10 · say "let's learn about under the hood"*

> Let's look under the hood: how sound becomes words, how a small neural network learns, and how you can follow the code that answers you.

Embeddings, a small neural network, speech in and out, model size – and following the code.

**Levels:** *basic* from grade 8, *more* from grade 9

## The questions

The child answers yes or no; then the teacher explains – the *why* is the lesson. The first questions (●) come at the first level, all of them at the next.

| | Question | Answer | What the teacher says then |
|---|---|---|---|
| ● | Can you follow, line by line, the code of a skill while it answers you? | **Yes** | Yes, on Emkay: the x-ray can record the skill's own code and play it back slowly. |
| ● | Can a computer turn a sentence into a list of numbers, so that sentences meaning the same get numbers close together? | **Yes** | Yes. That list is called an embedding. Emkay's m2v uses them to understand sentences it has never heard. |
| ● | Do two sentences have to share words to end up close together? | **No** | No. Turn off the light and switch the lamp off share almost no words, but mean the same – and land close together. |
| ● | Is Padatious, one of the ways Emkay understands, a small neural network that learns from example sentences? | **Yes** | Yes. It is trained on the example sentences each skill gives it – that's why the examples matter so much. |
| ● | Does speech recognition first turn the sound into a picture of its frequencies – a spectrogram? | **Yes** | Yes. The model looks at that picture of the sound over time and works out which words fit. |
|  | Is a bigger model always better on a small device? | **No** | No. A bigger model can be more accurate, but it is slower and uses more power and memory. That's why a weak device gets a smaller one. |
|  | Can a model that learned too few examples by heart fail at sentences that are only a little different? | **Yes** | Yes. That's called overfitting: it remembers the examples instead of learning what they have in common. |
|  | Does a voice like Piper turn text into speech sounds – phonemes – before it makes the sound? | **Yes** | Yes. First how the words are said, then the sound itself. |
