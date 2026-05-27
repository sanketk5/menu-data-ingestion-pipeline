# Automated Menu Intelligence Pipeline

### Vision Powered Data Extraction → Schema Validation → Intelligent Mapping → Excel Generation

<p align="center">

Production-grade multimodal pipeline for transforming unstructured restaurant menu images into structured business-ready datasets.

Built with a focus on automation, reliability, scalability, and maintainability.

</p>

---

## Problem Statement

Restaurant menus frequently exist as semi-structured visual documents:

* Images
* Scanned PDFs
* Flyers
* Printed menus

Extracting data manually from these sources is repetitive, error-prone, and difficult to scale.

The objective of this project is to automate the complete ingestion workflow:

**Menu Image → Structured JSON → Validation → Schema Mapping → Excel Output**

while preserving data integrity and existing formatting constraints.

---

## Solution Architecture

```text
                   ┌─────────────────┐
                   │ Menu Images     │
                   │ JPG / PNG       │
                   └────────┬────────┘
                            │
                            ▼
                ┌──────────────────────┐
                │ Gemini Vision API    │
                │ Multimodal OCR + NLP │
                └────────┬─────────────┘
                         │
                         ▼
              ┌─────────────────────┐
              │ Structured JSON     │
              │ Category / Items    │
              └────────┬────────────┘
                       │
                       ▼
            ┌────────────────────────┐
            │ JSON Schema Validation │
            └────────┬───────────────┘
                     │
                     ▼
           ┌──────────────────────────┐
           │ Reference Mapping Layer  │
           │ Category IDs / Metadata  │
           └────────┬─────────────────┘
                    │
                    ▼
            ┌─────────────────────┐
            │ Pandas Transformation│
            └────────┬────────────┘
                     │
                     ▼
            ┌─────────────────────┐
            │ Excel Population    │
            │ Preserve Formatting │
            └─────────────────────┘
```

---

## Key Design Decisions

### 1. Vision-first extraction

Traditional OCR struggles with:

* visual hierarchy
* category grouping
* descriptions
* add-ons
* noisy layouts

Instead of OCR-only approaches, this implementation uses **Gemini Vision API** to understand:

* menu structure
* category boundaries
* semantic relationships
* item metadata

This significantly improves extraction quality.

---

### 2. Validation before transformation

LLM outputs are probabilistic.

Before allowing downstream processing:

* JSON structure is validated
* required fields checked
* malformed responses rejected
* extraction failures surfaced early

Validation acts as a quality gate.

---

### 3. O(1) schema mapping

Reference entities are transformed into lookup dictionaries:

```python
category_lookup = {
    category["categoryname"].lower(): category
}
```

This avoids repeated scans and ensures scalable mapping performance.

Time complexity:

```text
O(n)
```

instead of:

```text
O(n²)
```

---

### 4. Formatting-safe Excel generation

Using:

```python
openpyxl.load_workbook()
```

instead of:

```python
df.to_excel()
```

prevents:

* formatting loss
* style corruption
* formula deletion
* merged-cell damage

Only values are injected into existing cells.

---

## Features

* Multimodal image understanding
* Automatic menu extraction
* Intelligent category recognition
* Schema validation
* Reference ID mapping
* Metadata population
* Excel template preservation
* Structured logging
* Exception handling
* Production-ready modular design

---

## Folder Structure

```text
menu-data-ingestion-pipeline/
│
├── script.py
├── data_reference.json
├── task_menu_1.png
├── task_menu_2.png
├── Python Dev Task Sample.xlsx
├── Python Developer Task.docx
├── requirements.txt
├── .env
├── README.md
```

---

## Tech Stack

| Layer              | Technology       |
| ------------------ | ---------------- |
| Language           | Python           |
| Vision Model       | Gemini 2.5 Flash |
| Data Processing    | Pandas           |
| Validation         | JSONSchema       |
| Excel Operations   | OpenPyXL         |
| Image Processing   | Pillow           |
| Environment Config | Python Dotenv    |

---

## Installation

Clone repository:

```bash
git clone https://github.com/yourusername/menu-data-ingestion-pipeline.git

cd menu-data-ingestion-pipeline
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create:

```env
.env
```

Add:

```env
GEMINI_API_KEY=your_api_key
```

---

## Run

```bash
python script.py
```

Generated output:

```text
filled_output_YYYYMMDD_HHMMSS.xlsx
```

---

## Error Handling Strategy

The system explicitly handles:

| Scenario                | Behaviour            |
| ----------------------- | -------------------- |
| unreadable image        | extraction exception |
| malformed LLM JSON      | validation failure   |
| missing fields          | schema rejection     |
| duplicate excel headers | protected mapping    |
| Excel file lock         | timestamped output   |
| category mismatch       | graceful fallback    |

---

## Example Output

Input:

```text
Menu Image
```

Output:

```text
Restaurant Metadata
Category IDs
Menu Categories
Items
Descriptions
Prices
Add-ons
Excel Export
```

---

## Future Improvements

Potential production extensions:

* batch image ingestion
* async processing
* queue architecture
* confidence scoring
* human review workflows
* vector search for menu normalization
* cloud deployment
* API endpoint exposure

---

## Engineering Philosophy

Reliable systems are not built by making the happy path work.

Reliable systems are built by designing for ambiguity, failures, and imperfect input.

This implementation focuses on correctness, resilience, and maintainability over shortcuts.
