# The x-ray and the live demos

What makes this teacher different: the assistant can show how it works while it works. On Emkay this is the **x-ray** – a screen that opens on "show me how you understood that", from *What's happening?*, or when the teacher opens it.

## Depth 1 – the steps

For every sentence, four steps:

1. **Heard** – what the speech recognition heard (and its other guesses, when the model gives them).
2. **Understood** – which steps of the pipeline tried, how sure each was, and which one won. A step that said no still shows its best guess: *Padatious thought you meant "set an alarm", 41 % sure – not sure enough.*
3. **What left the house** – the network log for that sentence: nothing, or which address and why.
4. **The voice** – which voice answered, and whether it runs on the device.

## Depth 2 – show the code

Each step has **Show the code**: the function that did the work, with its file, line, package and version and a link to the project – the speech recognition plugin, each step's matcher, the skill's own handler with the lines where it answers marked, and the voice. It is the real, running code.

## Depth 3 – follow the code

With *Follow the code of each sentence* on, Emkay records the chosen skill's own lines while it answers – which function starts, each line, the simple variables, what it returns – at full speed, so nothing gets slower. Afterwards **Follow the code** plays it back as slowly as the learner wants: step forward and back, the line that runs now, and the variables at that step.

From age 13, the teacher's demo uses it: it turns recording on, the child asks something, and the teacher tells what happened – *The date and time skill answered. Its code started in handle_query_time … it took 66 steps through 4 of its functions … it answered you in line 745* – and opens the player.

## The answer key is the assistant

- **Guess what Emkay does** (level 2): before the child answers, the teacher asks the real pipeline what it would do with the sentence, without running anything. After the answer: *I just asked myself: Padatious would have understood it, 81 percent sure.* On another assistant the same sentence can give another answer – and that is right too.
- **Which sentence means the same?** (level 3): after the answer, Emkay's own embedding model (m2v) measures how alike the sentences are. When the model picks a different one than the meaning says, the teacher says so: embeddings are good, but not perfect. A small model often goes for shared words – a good thing to talk about.
- **Which step tries first?** (level 4): the facit is the assistant's own pipeline, read from its configuration.
- **What the model would write next**: in Emkay Blocks, with a language model turned on, *What would the model write next?* shows the model's five best guesses for the next piece, with how sure it is. Click one, and it guesses again – one piece at a time.

## On a big screen

Open Emkay on the classroom screen (a browser in full screen) and let one child at a time talk to it, or type for them. Good moments to stop and talk:

- after a sentence Emkay misheard – what did it hear, and why?
- after a step said no – how sure was it, and how sure does it need to be?
- after an answer that needed the internet – what left the house?
- in *Follow the code* – find the line where it answers; what is in the variables?

Before the lesson, try the demos yourself: the first start downloads the models, which takes a few minutes.
