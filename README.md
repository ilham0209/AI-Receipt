# AI Resit

Upload a photo of a receipt and a local AI model reads the shop, date, receipt number and total. Ordinary code then checks the numbers before anything is saved.

> **This is a learning project.** I am a .NET developer building it to learn AI engineering step by step. It is still in progress and is not ready for real accounting or production use.

![Upload page](docs/upload.png)
![Receipt list](docs/senarai.png)

## Why I built this

Every shop prints its receipts differently, so a fixed rule such as "find the word TOTAL" soon breaks. An AI model copes with different layouts, but it can also be confidently wrong.

During testing, a photo had its total cut off. The model added up the items and returned a total that was not printed anywhere. This project is mostly about catching mistakes like that.

## How it works

```
Browser -> Blazor app (.NET 10) -> Python service (FastAPI) -> Gemma 3 (Ollama)
                  |
              SQL Server
```

1. **Prepare the photo:** straighten it, remove the background at the sides and split it in two, so small text looks larger to the model.
2. **Copy the text:** the model writes out what is printed on the receipt.
3. **Check the document type:** payslips, letters and forms are rejected.
4. **Extract the details:** the model returns JSON that follows a fixed schema.
5. **Check the answers:** every amount must be printed on the receipt, and `cash - change` must equal the total.
6. **Save:** the .NET app stores the result and blocks duplicates.

| Status | Meaning |
|---|---|
| `OK` | The numbers agree with each other |
| `SEMAK` | The total was read, but the payment could not be confirmed, so a person should review it |
| `MUAT NAIK SEMULA` | The total could not be confirmed, so the user is asked for a clearer photo |
| `DITOLAK` | The photo is not a receipt |

Duplicates are caught in two ways: the same image file is recognised by its SHA-256 hash before the model runs, and a different photo of the same receipt is recognised by its receipt number, date and total.

## Results

Measured on five real receipts from different shops:

| Field | Correct |
|---|---|
| Total | 5 / 5 |
| Date | 5 / 5 |
| Shop name | 4 / 5 |
| Receipt number | 3 / 5 |

Splitting the photo in two raised the shop, date and receipt number score from 7/15 to 12/15. I improved the code while looking at these same five receipts, so new receipts will probably score lower.

## Project structure

| Path | Purpose |
|---|---|
| `web/AiResit.Web/` | Blazor app: upload page, receipt list and database |
| `api_service.py` | Python service that the Blazor app calls |
| `receipt_reader.py` | Prompts and calls to the AI model |
| `image_straightener.py`, `image_cropper.py` | Straighten, crop and split the photo |
| `receipt_validator.py` | Decides the status |
| `tests/` | Accuracy tests with known answers |
| `legacy/` | Earlier command-line version that uses SQLite |
| `experiments/`, `exercises/` | Experiments and early exercises |

## Getting started

You need Windows, Python 3, the .NET 10 SDK, SQL Server LocalDB and [Ollama](https://ollama.com/download).

```
ollama pull gemma3:4b
python -m pip install -r requirements.txt
dotnet tool install --global dotnet-ef --version 10.0.*
dotnet ef database update --project web/AiResit.Web
start.bat
```

Then open the `http://localhost` address shown in the web app window. The model runs on your own computer, so no API key is needed.

To run the accuracy tests:

```
python -m tests.test_receipt_amounts
python -m tests.test_document_type
python -m tests.test_receipt_details
```

## Known limitations

- Very small or faded digits can still be misread, and a wrong receipt number is not detected.
- If the model swaps the total and the change, the check still passes.
- E-wallet and QR payments are always marked `SEMAK`.
- Dates are stored as printed, not in one standard format.
- There is no login, so it should only run on your own computer.
- Reading a new photo can take a minute or more.

## What I have learned so far

- When to use fixed rules and when to use an AI model
- Getting structured JSON from a model by using a schema
- Checking AI output with code instead of trusting it
- Measuring accuracy before and after each change
- Splitting one hard task into smaller ones to find where errors come from
- Connecting a Python AI service to a .NET application

## Next steps

- [ ] Suggest which receipts may qualify for Malaysian tax relief, with page references to the official guide (RAG)
- [ ] Store dates in one format
- [ ] Recognise QR and e-wallet payments