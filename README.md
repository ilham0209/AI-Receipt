# AI Receipt

Reads photos of receipts with a local AI model, checks the numbers, and saves the result to a database.

> **This is a learning project.** I am a .NET developer building it to learn AI engineering step by step. It is still in progress and is not ready for real accounting or production use.

## Why I built this

Typing receipts into a spreadsheet by hand is slow, and every shop prints its receipts differently. A fixed rule such as "find the word TOTAL" breaks as soon as a shop writes "Jumlah" or "Amount Due" instead.

This project explores two questions:

1. Can an AI model read receipts in different layouts without a rule for each shop?
2. How do you handle the times when the model is wrong?

The second question matters most. Early on, the model returned a total that did not appear anywhere on the receipt. Since then, no AI answer is marked `OK` until ordinary code has checked it.

## How it works

```
photo -> straighten -> copy text (AI) -> extract numbers (AI) -> check -> save
```

1. **Straighten:** OpenCV finds the tilt angle and rotates the photo.
2. **Copy text:** the model writes out the text on the receipt.
3. **Extract numbers:** the model returns the total, cash, change and card amount as JSON.
4. **Check:** the code confirms that `cash - change = total`, or `card = total`.
5. **Save:** the result goes into SQLite, and a receipt with identical text is not saved twice.

Each receipt gets one of two statuses:

| Status | Meaning |
|---|---|
| `OK` | The numbers agree with each other |
| `SEMAK` | Something is missing or does not match, so a person should review it |

## Files

| File | Purpose |
|---|---|
| `ai_resit.py` | Main program, processes every photo in `masuk/` |
| `lurus.py` | Detects the tilt and straightens the photo |
| `pembaca.py` | Sends the photo and text to the AI model |
| `simpan.py` | Saves results to the database and rejects duplicates |
| `lihat.py` | Prints the saved receipts |
| `uji.py` | Scores the number extraction against known answers |

## Getting started

You need Python 3 and [Ollama](https://ollama.com/download). The model runs on your own computer, so no API key is needed.

```
ollama pull gemma3:4b
python -m pip install -r requirements.txt
```

Create a folder named `masuk`, put your `.jpg` receipt photos in it, then run:

```
python ai_resit.py
python lihat.py
```

To check the accuracy of the number extraction:

```
python uji.py
```

## Known limitations

- Photos have only been tested with three generated sample receipts. Real receipts are the next step.
- The check is not perfect. If the model swaps the total and the change, the numbers still agree.
- E-wallet payments are not supported yet.
- Photos tilted more than 20 degrees, upside down or taken from the side may fail.
- A new photo can take 45 seconds or more on my laptop.

## What I have learned so far

- When to use fixed rules and when to use an AI model
- Getting structured JSON from a model by using a schema
- Checking AI output with code instead of trusting it
- Measuring accuracy with test cases before and after a change
- Splitting one hard task into two smaller ones to find where errors come from

## Next steps

- [ ] Test with real receipts from different shops
- [ ] Support e-wallet payments
- [ ] Extract the shop name, date and receipt number
- [ ] Build a .NET API and a review page for `SEMAK` receipts
