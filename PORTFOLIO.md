# Personal Study Room
`Web App` `ML / RAG` `In Testing`

![Preview](assets/study-library.png)

**Summary:** Cloud AI tools need uploads of private books and a paid API. This app runs a small local model on a CPU laptop, indexes documents once, and answers with page citations. Everything stays on your computer.

**Key Features**
- Cited answers from your PDFs, with a click to the highlighted page
- Multi-paper comparison and an editable literature-review table
- Dataset profiling with quality checks and ML advice
- Flashcards with spaced review, and an activity dashboard with a personal study log

**Tech Stack:** Python · Streamlit · Ollama (qwen2.5:3b) · ChromaDB · BGE-small · PyMuPDF · scikit-learn

**Results:** 52 automated tests and 85 browser checks passed; real answer quality and speed are still being measured.

**Links:** [GitHub](https://github.com/your-username/personal-study-room) | [Live Demo](#) | [View Details](#view-details)

---

## View Details

### Overview
Personal Study Room is a local workspace with four sections: Study Library, Research Studio, Dataset Lab and Converter.
I built it to study from my own AI/ML books and papers without paid APIs or a GPU.
It uses retrieval, so only the few relevant chunks are sent to the model for each question.

### Problem Statement
Private documents and data should not have to leave the laptop, and many people cannot pay for APIs or GPUs.
Tools that re-read whole documents on every question are slow and costly.

### Proposed Solution
Parse each file once, split it into chunks, embed them with BGE-small and store them in ChromaDB.
A question retrieves only the best chunks and a local qwen2.5:3b model answers from them, citing the page.

### Architecture
![Architecture](assets/architecture.png)
*Index each file once, retrieve a few passages per question, answer locally with page citations.*

### Screenshots
![Home page](assets/home.png)
*Home: top menu, no sidebar, one click into each tool.*

![Study Library](assets/study-library.png)
*Study Library with a PDF indexed. Real answers will be added after testing with the real model.*

![Documentation](assets/documentation.png)
*Documentation page: 15 sections with search and diagrams.*

### My Contribution
<!-- Edit this to say what you did. Suggested starting point: -->
I designed the product, set the requirements phase by phase, tested each build on my own machine and reported failures. I built the code with Claude as an AI coding assistant.

### Challenges & Learnings
- Small models ignore context that is too long, so I limited retrieval to a few short excerpts.
- Comparison questions dropped some papers, so retrieval now guarantees one excerpt per paper.
- Deleting a chat left its files behind, so deletion now removes the PDFs, datasets and review data too.
- Meaning search missed exact names and numbers, so retrieval now merges it with an exact-word search (a test shows it finds a page the meaning search misses).
- Markdown cannot show merged table cells, so tables with merged cells are now written as HTML to keep their layout.

### Detailed Results
| Check | Result |
|-------|--------|
| Automated tests in the repository | 52 passed |
| Browser checks in a sandbox (stub model) | 85 passed |
| Responsive layout (1440 / 900 / 390 px) | no horizontal overflow |
| Text contrast | ≥ 4.5:1 |
| Real-model answer quality and speed | not yet measured |

### Future Improvements
Measure answer quality on a test question set, add a password gate and a free online deployment.
