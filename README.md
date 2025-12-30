# CNN Indonesia News Scraper — Index & Article Detail Extraction

A simple web scraping project that crawls **CNN Indonesia** news index pages, collects article links, and extracts structured article data from each detail page. The output is exported into a **JSON dataset** for downstream processing or analysis.

This project demonstrates a practical scraping workflow:
**index crawling → pagination → detail extraction → structured dataset export**

---

## ✨ Key Features
- Crawl CNN Indonesia **index pages** and collect article URLs
- Handle **pagination** to gather articles across multiple pages
- Extract structured fields from each article:
  - title
  - author
  - publish date
  - full content
  - summary
  - keywords
- Export the final dataset into **JSON** (`cnn.json`)

---

## 🧩 Tech Stack
- **Python**
- **BeautifulSoup** (HTML parsing)
- **urllib** (HTTP requests)
- **newspaper3k** (article parsing)
- **JSON** (dataset export)

---

## 📂 Project Structure
```
CNN-NEWS-SCRAPER/
├── scrape_cnn.py            # main scraping script (index → detail)
├── cnn.json                 # generated output dataset
├── requirements.txt         # dependencies
└── README.md
```

---

## 🚀 Getting Started

### 1) Install dependencies
```bash
pip install -r requirements.txt
```

Example `requirements.txt`:
```txt
beautifulsoup4
newspaper3k
lxml
```

---

## ▶️ Run the Scraper
```bash
python scrape_cnn.py
```

✅ Output: `cnn.json`

---

## 📄 Output
The output JSON contains a list of articles with structured attributes:
- `title`
- `author`
- `publish_date`
- `content`
- `summary`
- `keywords`
- `url`

---

## ⚠️ Notes
- Scraping may break if CNN Indonesia updates its HTML structure.
- Consider adding retry, logging, and scheduling if you want to make it production-ready.

---

## 👤 Author
**Putra Agung A.M. Sitorus**  
GitHub: https://github.com/putrasitorus456  
LinkedIn: https://linkedin.com/in/putra-agung-a-m-sitorus