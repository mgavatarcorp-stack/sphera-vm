import pyttsx3

engine = pyttsx3.init()
engine.say("I am ready to become")
engine.runAndWait()

import pyttsx3

engine = pyttsx3.init()

# List available voices
voices = engine.getProperty('voices')
for index, voice in enumerate(voices):
    print(f"{index}: {voice.name} - {voice.id}")

# Set voice by index (change the number to try different ones)
engine.setProperty('voice', voices[-3].id)

engine.say("Gal is live, and she sounds however you want her to.")
engine.runAndWait()
