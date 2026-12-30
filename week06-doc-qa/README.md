## What I learned

- **RAG means Retrieval, Augmented, Generation.** The program finds the closest chunks in the
  database with vector search, adds them to the question, and Claude writes the answer from them.
- **A test only finds what it checks.** My test showed 10/10, but two answers were in the wrong
  language. I added a language check, then made Claude name the question's language before
  answering. That fixed both.
- **A bot should show its source.** The user can see what the answer is based on, and open the
  file to check the details.