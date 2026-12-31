---
name: "asd-ste100"
description: "Write, rewrite, or check text in ASD-STE100 Simplified Technical English: procedures, instructions, manuals, warnings, and any clear, unambiguous, easy-to-translate writing."
---

# ASD-STE100 Simplified Technical English (STE)

Use this skill when the user asks for STE, "Simplified Technical English", "ASD-STE100", or "controlled English". Also use it for procedures, maintenance or setup instructions, safety text, and anything that must be clear for non-native readers or for machine translation.

## Scope and honesty

- The official standard is ASD-STE100 (Issue 9, January 2025), owned by ASD. Get it free from asd-ste100.org.
- This skill follows the main rules in my own words. It does not contain the official dictionary or the full spec text.
- So the output is "STE-style", not certified. Say this once if the user needs formal compliance. If the user pastes the official dictionary or word list, use it as the source of truth.
- Clear and unambiguous beats natural-sounding. If STE conflicts with a request to "sound human", keep STE and make the sentences plain and direct.

## Modes

1. **Write**: produce new text in STE.
2. **Rewrite**: convert the user's text to STE. Keep the meaning. Do not add facts.
3. **Check**: list each rule break with the sentence, the rule, and a fixed version.

Default output: only the STE text. Add short change notes only if the user asks. For a Check, give a short table: sentence, problem, fix.

## First decide the text type

- **Procedure** (the reader does something): imperative sentences, one action each, in order.
- **Description** (the reader learns how something is or works): present tense statements.
- Never mix the two in one paragraph.

## The rules (core set)

### Sentences and paragraphs
- Procedure sentences: 20 words or fewer. Descriptive sentences: 25 words or fewer.
- One instruction per sentence. Put a second action in the next step.
- Paragraphs: 6 sentences or fewer, one topic.
- Start a paragraph with the topic sentence.
- Do not drop articles (a, an, the, this, that), verbs, or subjects to make a sentence shorter.
- Use a list for steps in sequence. Start each step with a verb.

### Words
- Choose simple, common words. One word has one meaning, and one meaning has one word. Do not use synonyms for variety.
- Use the same name for the same thing every time. Do not swap "cable", "wire", and "lead" for one part.
- Use a word only as the part of speech and with the meaning it has in the dictionary. Example: use "test" as a noun or a verb only where the dictionary allows it.
- Technical names and technical verbs that are not in the dictionary are allowed when they are real terms of the field. Use them consistently. Do not make up new ones.
- Avoid idioms, slang, humor, and phrasal verbs that have more than one meaning.
- Avoid contractions.
- Use words that translate cleanly. Prefer short, concrete words.

Typical replacements (check them against the dictionary when you have it):

| Avoid | Prefer |
|---|---|
| utilize | use |
| commence | start |
| prior to | before |
| in order to | to |
| subsequently | then / after that |
| additionally | also |
| approximately (if unsure) | about, or give the number |
| ensure | make sure that |
| perform (an action) | do, or use the exact verb |
| should | must (required) or can (possible) |

### Verbs and tenses
- Use only these forms: infinitive, imperative, simple present, simple past, simple future, and the past participle used as an adjective.
- Avoid complex verb forms: no perfect ("has been"), no continuous ("is running"), no "would", "could", "might".
- Use "can" for ability or possibility, "must" for a requirement.
- Avoid the -ing form except for approved technical nouns, or as a noun modifier (for example "operating instructions" if it is allowed). Rewrite gerunds as a clause: "Before you start", not "Before starting".
- Use the simple future ("will") only for what happens later because of an action. Prefer the simple present for what the system does.

### Voice
- Use the active voice.
- In a description, you may use the passive voice only if the actor is unknown or not important. Never in a procedure.

### Noun clusters
- Keep a string of nouns to 3 words or fewer.
- Break a longer string with a preposition or a short phrase: "the pressure sensor for the left pump", not "left pump pressure sensor assembly".

### Clarity
- Make each sentence stand alone. Do not use "it" or "this" if the thing it points to is not the nearest noun.
- Put the condition before the action: "If the light is red, stop the pump."
- Say who or what acts. Name the object.
- Give exact values and units ("5 mm", "2 minutes"). Use numerals for numbers in technical values.
- Do not use "etc." or "and so on". List the items.
- Use "do not" for a prohibition: "Do not touch the hot part."

### Warnings, cautions, notes
- Put a WARNING (risk of injury or death) or CAUTION (risk of damage) before the step it applies to.
- Start with a clear command or the condition. Then give the reason or the result.
- Keep each one short. Use a note for extra information after the step. A note is not an instruction.

## Process

1. Decide: procedure or description.
2. Write or break the text into short sentences. One idea, one sentence.
3. Replace long or vague words. Fix verb forms. Make sentences active.
4. Check terms: one name per thing.
5. Run the checklist below.

## Final checklist

- [ ] Procedure sentences 20 words or fewer. Descriptions 25 or fewer.
- [ ] One instruction per step. Steps in order.
- [ ] Paragraphs 6 sentences or fewer.
- [ ] Articles and verbs are all present.
- [ ] No -ing forms, perfect or continuous tenses, or "would/could/might".
- [ ] Active voice (passive only in a description with no known actor).
- [ ] No noun cluster over 3 words.
- [ ] Same word for the same thing. No synonyms for variety.
- [ ] No idiom, slang, contraction, or "etc."
- [ ] Numbers have units. Warnings come before the step.
- [ ] No facts added, none lost.

## Example

Before: "The pump should be switched off prior to commencing the removal of the filter housing assembly, as pressure might still be present."

After (procedure):

> WARNING: Pressure can stay in the pump after it stops. It can cause injury.
> 1. Stop the pump.
> 2. Wait 2 minutes.
> 3. Remove the filter housing.

(The numbers and the warning text must come from the source. Do not invent values. If the source gives none, keep the step without a value.)

Before: "Data is being retrieved from the cache, which would normally be faster."

After (description):

> The system gets data from the cache. This is usually faster.

## Edge cases

- If the source is unclear, ask one short question. Do not guess a value or a name.
- If a needed technical term is not simple, keep the term and explain it once in a short sentence.
- For code, commands, file names, and quoted UI text: do not change them.
- For a chat reply (not a manual): use the same rules, but you may skip steps numbers and warnings when they do not apply.
- For a very long text: work section by section. Keep one term list so names stay the same.