# 11. How OpenVoiceOS works

*Track: How AI works · level 4 · grade 10 · say "let's learn about how ovos works"*

> OpenVoiceOS is many small parts that talk by sending messages on a bus. Let's look at how they fit together.

OVOS' architecture: the messagebus, the pipeline, plugins, sessions.

**Levels:** *basic* from grade 10, *more* from grade 10

## The questions

The child answers yes or no; then the teacher explains – the *why* is the lesson. The first questions (●) come at the first level, all of them at the next.

| | Question | Answer | What the teacher says then |
|---|---|---|---|
| ● | Can you ask the pipeline what would match a sentence without running any skill? | **Yes** | Yes. ovos-core answers intent.service.intent.get with the match – that is how I guess what I would do in my lessons. |
| ● | Do the parts of OpenVoiceOS talk to each other by sending messages on a bus? | **Yes** | Yes. Speech recognition, the pipeline, the skills and the voice each send and listen for messages on the messagebus. That's why a part can be swapped or run somewhere else. |
| ● | Is the order of the pipeline set in the configuration? | **Yes** | Yes. In mycroft.conf, under intents and pipeline. You can change it, or leave a step out. |
| ● | Are speech recognition, voices and intent matchers plugins that can be swapped? | **Yes** | Yes. OpenVoiceOS is built from plugins, so Emkay can use Whisper in the browser and another assistant a server. |
| ● | Do skills call each other's functions directly? | **No** | No. They send messages on the bus. A skill doesn't need to know which other skill answers – only the message. |
|  | Does a skill that is in a conversation get to hear the next sentence before the rest of the pipeline? | **Yes** | Yes. That is converse: the skill you just talked with gets the first chance – it is early in the pipeline. |
|  | Can a voice assistant only have one language at a time? | **No** | No. OpenVoiceOS can load several languages, and the session says which one this sentence is in. |
|  | Does a session carry the language, pipeline and context of each speaker or device? | **Yes** | Yes. That's how one OpenVoiceOS can serve several devices, each in its own language. |
