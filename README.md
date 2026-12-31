# AI Resit

Upload a photo of a Malaysian receipt. A local AI model reads it, then checks which items **may qualify for income tax relief** and shows the page and passage of the official guide behind each answer.

Everything runs on your own computer. No API key, and no receipt leaves the machine.

> **This is a learning project.** I am a .NET developer building it to learn AI engineering step by step. It is not tax advice and is not ready for real accounting use.

![Tax relief result with the page and passage from the official guide](docs/upload.png)

An item that the guide rules out is marked as excluded, with the exact words in bold:

![Reading glasses marked as excluded, with the passage that excludes them](docs/excluded.png)

Saved receipts:

![List of saved receipts](docs/senarai.png)

The interface is in Malay by default, with a switch to English. Quotes stay in Malay, the language of the guide.

## Why I built this

Every shop prints its receipts differently, so a fixed rule such as "find the word TOTAL" soon breaks. An AI model copes with different layouts, but it can also be confidently wrong.

During testing, a photo had its total cut off. The model added up the items and returned a total that was not printed anywhere. This project is mostly about catching mistakes like that.

## How it works

```
Browser -> Blazor app (.NET 10) -> Python service (FastAPI) -> Gemma 3 4B, bge-m3 (Ollama)
                  |                          |
              SQL Server              Qdrant (tax guide)
```

### 1. Reading the receipt

1. **Prepare the photo:** straighten it, crop the background and split it in two, so small text looks larger to the model.
2. **Copy the text:** the model writes out what is printed on the receipt.
3. **Check the document type:** payslips, letters and forms are rejected.
4. **Extract the details:** the model returns JSON that follows a fixed schema.
5. **Check the answers:** amounts, dates and receipt numbers must appear in the copied text, and `cash - change` must equal the total. A misspelled shop name is replaced by the closest line on the receipt.
6. **Save:** the .NET app stores the result and blocks duplicates.

| Status in code | Meaning |
|---|---|
| `OK` | The numbers agree with each other |
| `SEMAK` (review) | The total was read, but the payment could not be confirmed |
| `MUAT NAIK SEMULA` (upload again) | The total could not be confirmed, so a clearer photo is needed |
| `DITOLAK` (rejected) | The photo is not a receipt |

Duplicates are caught in two ways: the same image file by its SHA-256 hash, and a different photo of the same receipt by its receipt number, date and total.

### 2. Checking tax relief (RAG)

The tax relief pages of the 2025 guide are split into 45 passages, one per relief item. Each keeps its code, year and page number. For every item on the receipt:

1. **Check the year:** if there is no guide for the year on the receipt, stop and say so.
2. **Check exclusions with code:** if the guide says "not including" this item, the answer is *Excluded*. No model is involved.
3. **Describe the item:** the model turns a receipt line into a general description, using the shop name as context.
4. **Search:** `bge-m3` embeddings and Qdrant find the three closest passages for that year.
5. **Choose:** the model picks one of those passages, or an everyday category such as food or clothing.
6. **Build the answer with code:** the quote and page number are copied from the stored passage, never written by the model.

The model only describes and chooses. It cannot invent a quote or a page number, although it can still choose the wrong passage.

## Results

### Tax relief

| Test | Result |
|---|---|
| Development set, model does everything (first version) | 6 / 16, with 3 wrong answers |
| Development set, current version | 16 / 16 |
| Held-out set, first run | 9 / 10 |
| Correct passage in the top 3, development set | 12 / 12 |
| Correct passage in the top 3, held-out set | 8 / 8 |

Answers for the held-out set were written before the first run. These are small sets that I wrote myself, so treat the scores as a guide to progress, not as real-world accuracy.

On four real receipts, wrong claims fell from 4 to 0. I fixed the code using those same receipts, and none of them contained an item that qualifies, so this only shows fewer false claims.

### Reading receipts

Measured on five real receipts from different shops, before the shop name correction was added:

| Field | Correct |
|---|---|
| Total | 5 / 5 |
| Date | 5 / 5 |
| Shop name | 4 / 5 |
| Receipt number | 3 / 5 |

Splitting the photo in two raised the shop, date and receipt number score from 7/15 to 12/15. I improved the code while looking at these same receipts, so new ones will probably score lower.

## Getting started

You need Windows, Python 3.12, the .NET 10 SDK, SQL Server LocalDB and [Ollama](https://ollama.com/download).

**1. Install the models, packages and database**

```
ollama pull gemma3:4b
ollama pull bge-m3
python -m pip install -r requirements.txt
dotnet tool install --global dotnet-ef --version 10.0.*
dotnet ef database update --project web/AiResit.Web
```

**2. Download the tax guide**

The guide belongs to LHDN (the Inland Revenue Board of Malaysia), so it is not included here. Download [Nota Penerangan BE 2025](https://www.hasil.gov.my/wp-content/uploads/notapenerangan_be2025_1.pdf) from the LHDN website and save it as:

```
rag/documents/notapenerangan_be2025_1.pdf
```

**3. Build the search index**

```
python -m rag.index_builder
python -m rag.qdrant_store
```

**4. Start the app**

```
start.bat
```

Then open the `http://localhost` address shown in the web app window.

## Tests

Close the Python service first, because it locks the Qdrant folder.

```
python -m tests.test_receipt_amounts
python -m tests.test_document_type
python -m tests.test_receipt_details
python -m tests.test_shop_name
python -m tests.test_receipt_items
python -m tests.test_guide_chunks
python -m tests.test_retrieval huraian
python -m tests.test_qdrant_parity
python -m tests.test_answer_validator
python -m tests.test_tax_answers
python -m tests.test_tax_answers simpanan
```

`simpanan` runs the held-out set.

## Project structure

| Path | Purpose |
|---|---|
| `web/AiResit.Web/` | Blazor app: pages, translations and database |
| `api_service.py` | Python service with two endpoints: `/baca` (read) and `/cukai` (tax) |
| `receipt_reader.py` | Prompts and model calls for reading receipts |
| `image_straightener.py`, `image_cropper.py` | Straighten, crop and split the photo |
| `receipt_validator.py` | Decides the status |
| `rag/` | Guide splitting, embeddings, search and tax relief decisions |
| `tests/` | Accuracy tests with known answers |
| `legacy/` | Earlier command-line version that uses SQLite |
| `experiments/`, `exercises/` | Experiments and early exercises |

File and class names are in English. Functions, prompts and JSON fields are in Malay, because I wrote them while learning.

## Known limitations

- Only the 2025 guide is loaded. Receipts from other years get no tax relief answer.
- The app does not check personal conditions or how much of a limit is already used, so the most it says is "may qualify".
- Short or unclear item names on receipts can be misunderstood, and small wording changes can alter the model's answer.
- A misspelled item can appear twice, because the two halves of the photo overlap.
- Small or faded digits can be misread, and a wrong receipt number is not detected.
- If the model swaps the total and the change, the check still passes.
- E-wallet and QR payments are always marked for review.
- Dates are stored as printed, not in one standard format.
- There is no login, so it should only run on your own computer.
- Without a GPU, reading a new photo can take a minute or more.

## What I learned

- When to use fixed rules and when to use an AI model
- Getting structured JSON from a model by using a schema
- Building RAG step by step: splitting, embeddings, search and grounded answers
- Letting code, not the model, write quotes and page references
- Measuring before and after each change, with a held-out set
- Splitting one hard task into smaller ones to find where errors come from
- Connecting a Python AI service to a .NET application

## Next steps

- [ ] Load guides for other years
- [ ] Test on more receipts that contain qualifying items
- [ ] Store dates in one format
- [ ] Recognise QR and e-wallet payments
