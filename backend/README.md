# Roman Urdu AI online backend

This service provides `POST /v1/convert` and calls the Gemini API. It keeps the provider key on the server.

## Run
1. Install Node.js 20+.
2. Set `GEMINI_API_KEY` in the server environment (do not commit it).
3. Optionally set `GEMINI_MODEL` and `PORT`.
4. Run `npm start`.
5. Deploy behind HTTPS. Test `GET /health` and `POST /v1/convert`.

## Android configuration
Build the Android project with a Gradle property containing your deployed HTTPS endpoint:

`./gradlew assembleDebug -PROMAN_URDU_AI_ENDPOINT=https://YOUR-DOMAIN`

Use the exact property spelling `ROMAN_URDU_AI_ENDPOINT` (uppercase). Example:

`./gradlew assembleDebug -PROMAN_URDU_AI_ENDPOINT=https://your-domain.example`

If the endpoint is empty or unreachable, the keyboard immediately uses its offline converter. The app sends only the current Roman word; it does not send surrounding text from the app being typed into. It only applies the AI result if the local converted text is still immediately before the cursor.

## Production security
The included per-IP throttle is only a basic safeguard. Before making this public, add user/device authentication, quotas, monitoring, and abuse controls at the hosting layer. Keep the OpenAI key in the host's secret manager/environment variables. API use is billed separately from ChatGPT subscriptions.
