# SECURITY — Alpha Analyzer

## Scope

This document covers repository and runtime security rules for Alpha Analyzer.

## Secrets

Secrets must remain outside Git.

Current OpenAI secret source:

```text
/home/potrzebuje/Projects/Secrets/chatgpt.php
```

This file must never be committed, copied into docs, printed in logs, or pasted into chat.

## Admin token

Admin token path:

```text
/home/potrzebuje/Projects/alpha_analyzer/data/admin_update_token.txt
```

Rules:

- do not commit the token;
- do not print token value;
- do not include token value in examples;
- do not log token value;
- verify only token file existence and server-side behavior.

## Runtime data

Do not commit:

```text
data/
logs/
tmp/
archive/
*.db
*.log
*.tar.gz
__pycache__/
*.pyc
admin_update_token.txt
Secrets
```

## OpenAI cost/security risk

LLM changes must verify:

- max output token limit;
- timeout behavior;
- source context size;
- no secret leakage;
- no uncontrolled retry loop;
- no public endpoint causing uncontrolled OpenAI spending.

## Operational rule

Security, access, credential exposure, and OpenAI cost risks override normal feature sequencing.
