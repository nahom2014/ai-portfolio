# AI Application Portfolio

I am a backend engineer (Java) who builds applications with large language models.
This repository has two finished projects and the exercises that led to them.

Both projects are tested automatically, and each README shows the scores, the mistakes the tests found,
and the known limitations.

## Projects

### 1. [Hotel Reservation Assistant](week04-reservation-assistant)

A chat assistant that checks rooms, and makes, looks up, and cancels bookings. It replies in the
customer's language, and never changes a booking until the customer clicks **Confirm**.

![Reservation assistant](week04-reservation-assistant/screenshot.png)

- **Skills:** tool use, an agent loop without a framework, safety rules in code, Docker
- **Test result:** 14/24 before the fixes, 24/24 after, and 6/6 on new questions
- **Uses:** my own [reservation API](https://github.com/nahom2014/reservation-api) (FastAPI)

### 2. [設計書 Q&A Bot](week06-doc-qa)

Answers questions about Word and PDF design documents, and shows which section each answer came from.
If the documents don't have the answer, it says so.

![Design document Q&A bot](week06-doc-qa/screenshot.png)

- **Skills:** RAG, embeddings, PostgreSQL + pgvector, Claude as a judge
- **Test result:** 19/20 on questions that were never used to improve it

## Tools

Python, Claude API, Voyage AI embeddings, PostgreSQL + pgvector, FastAPI, Streamlit, Docker

## Exercises

| Folder | What I practiced |
|---|---|
| [week02-llm-basics](week02-llm-basics) | First API calls, chat history, and streaming |
| [week03-prompt-engineering](week03-prompt-engineering) | Classifying customer messages in four languages, with JSON output |
| [week04-tool-use](week04-tool-use) | Notes on how tool use works |
| [week05-vector-search](week05-vector-search) | Searching hotel policies by meaning, with test results |