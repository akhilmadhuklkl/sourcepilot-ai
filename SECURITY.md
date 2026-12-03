# Security

## Secrets

- Never commit `services/api/.env` or any file containing a real API key.
- Keep Gemini, database, and JWT secrets in local environment files or a deployment secret manager.
- The tracked `.env.example` files contain placeholders only.
- If a key is exposed, revoke it immediately in the provider console and create a replacement.

## Local development

Use `services/api/.env` for backend secrets. Confirm the file is ignored before committing:

```powershell
git check-ignore services/api/.env
```

## Reporting an issue

Do not publish credentials, tokens, or private documents in a GitHub issue. Report security concerns privately to the repository owner with reproduction details and the affected commit.
