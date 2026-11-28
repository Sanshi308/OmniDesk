# OmniDesk
Local-first salon support demo. Synthetic dataset (183 rows), not real customer data. Offline TF-IDF models are included; Gemini models require training with an API key. The negative complaint priority exception precedes the requested gate rules.

## Windows local demo
Install Docker Desktop, start it, extract this ZIP, open PowerShell in OmniDesk:
```powershell
Copy-Item .env.example .env
docker compose up --build
```
Open http://localhost:3000, password `demo123`. API docs: http://localhost:8000/docs. Live Demo: send each of the three preset messages. Open Inbox to inspect and send manual replies. Analytics and ML Insights show actual stored messages and offline cross-validation metrics. Stop with `docker compose down`.

Test from another terminal with Python and requests installed: `python tests/demo_test.py`.

## ML
`python data-pipeline/generate.py` regenerates synthetic data. `python ml.py` trains and evaluates models. For Gemini, set EMBEDDING_MODE=gemini and GEMINI_API_KEY in the shell before training. Use the same embedding mode in both API and worker. FAQ vectors are recomputed from current FAQ questions with persistent Gemini caching. Exact FAQ answer is returned verbatim for grounding (no generative paraphrase). Synthetic template overlap and demo messages in training data mean scores are not independent real-world validation.

## Architecture
Channels -> FastAPI -> SQLite queue / Service Bus -> worker / Azure Function -> SQLite / Cosmos DB -> API -> Next.js polling. Only worker delivers messages. Telegram webhook requires HTTPS and a secret; simulated messages never contact Telegram. Owner alert is an inbox badge, not a separate push notification. Gmail is not integrated.

## Azure deployment status
Azure adapters and Function entry point are included, but cloud provisioning, Blob model loading and deployment are not completed or verified. Do not treat this as a deployed Azure project. Service Bus and storage may consume student credits. Local single-worker queue is for demonstration, not production exactly-once delivery.

## Five minute demo
0:00 Explain architecture and local/cloud mode. 0:45 Login and show FAQ manager. 1:15 Send routine FAQ, angry complaint and vague request. 2:30 Inspect routing and manually reply. 3:30 Show analytics and ML metrics. 4:30 Explain Azure migration and limitations.

## Viva
- Why queue? Decouples ingestion and processing, absorbs bursts.
- Why Functions? Event-driven compute; outbound delivery isolated from API.
- Why Cosmos? Flexible document storage with partitioning.
- Why logistic regression? Efficient multiclass baseline with probabilities.
- Why cosine? Compares vector direction independent of magnitude.
- Why confidence gate? Prevents uncertain or negative messages from automatic replies.
- Why five-fold CV? Estimates performance across multiple stratified splits.
- Is similarity a probability? No; it is a retrieval score, not calibrated correctness.
- Why Docker? Reproducible runtime and dependency isolation.
- Why polling? Simple reliable updates without persistent sockets.
