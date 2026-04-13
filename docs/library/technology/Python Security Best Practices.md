<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

# Python Security Best Practices

## Purpose

This document defines security practices for Python code, dependencies, runtime behavior, and deployment. The goal is to reduce risk from unsafe input, dependency attacks, secret exposure, privilege misuse, and insecure execution.

## Core principles

- **Default to least privilege.** Run code with the minimum permissions required.
- **Validate all input.** Treat external data as untrusted.
- **Prefer safe libraries and APIs.** Use standard, well-maintained packages over ad hoc implementations.
- **Fail securely.** Do not leak secrets, internals, or stack traces to users.
- **Keep dependencies small.** Every package increases supply-chain risk.
- **Make security explicit.** Document assumptions, trust boundaries, and sensitive operations.


## Code security

### Input handling

- Validate and sanitize all user input.
- Use allowlists instead of denylists when possible.
- Enforce type, length, range, and format checks early.
- Never trust data from files, environment variables, HTTP requests, queues, or external services.


### Injection prevention

- Avoid string concatenation for SQL, shell commands, LDAP, or template rendering.
- Use parameterized queries for databases.
- Use safe subprocess patterns and avoid `shell=True` unless absolutely necessary.
- Escape or encode output based on the target context.


### Error handling

- Handle exceptions intentionally.
- Return generic user-facing errors.
- Log details securely for operators, not end users.
- Avoid exposing stack traces, file paths, tokens, or internal system information.


### Logging

- Do not log passwords, API keys, tokens, session identifiers, or personal data unless strictly required.
- Redact sensitive fields before writing logs.
- Treat logs as sensitive data.
- Use structured logging so security events are easier to search and audit.


### Secrets management

- Store secrets outside source code.
- Use environment variables, secret managers, or mounted secret files.
- Rotate secrets regularly.
- Never commit credentials, tokens, certificates, or private keys to version control.
- Scan repositories for accidental secret exposure.


## Dependency security

- Pin dependencies to known-good versions.
- Review dependency updates before merging.
- Prefer minimal, well-maintained packages with active security support.
- Remove unused dependencies.
- Use lockfiles or reproducible install processes.
- Audit dependencies for known vulnerabilities.
- Verify package origin and integrity when possible.


## Python-specific guidance

### Virtual environments

- Use one isolated environment per project.
- Never install project dependencies globally.
- Recreate environments from dependency files rather than manual setup.
- Keep `.venv` or equivalent out of version control.


### Safe standard library use

- Prefer `pathlib` over manual path concatenation.
- Use `secrets` for secure randomness, not `random`.
- Use `hashlib` and `hmac` correctly for cryptographic operations.
- Use `ssl` with certificate validation enabled.
- Use `subprocess.run([...], shell=False)` for command execution when possible.


### Serialization and deserialization

- Avoid unsafe deserialization formats for untrusted input.
- Do not unpickle data from untrusted sources.
- Validate JSON schema or structure before using parsed data.
- Be cautious with YAML loaders; use safe loaders only.


### Dynamic execution

- Avoid `eval`, `exec`, and dynamic imports unless there is no safer alternative.
- If dynamic behavior is required, constrain inputs and isolate execution.
- Never execute untrusted code in the main runtime.


### File handling

- Validate file paths before use.
- Prevent path traversal by normalizing and restricting file access.
- Use secure temporary files and predictable cleanup.
- Restrict file permissions for generated artifacts and secrets.


## Web and API security

- Use HTTPS for all external communication.
- Validate certificates and reject insecure transport.
- Authenticate every sensitive request.
- Authorize actions separately from authentication.
- Add timeouts, retries, and backoff for network calls.
- Protect against SSRF by restricting outbound destinations when applicable.
- Set explicit request size limits.
- Validate and normalize remote responses before processing them.


## Runtime and deployment security

- Run services as non-root whenever possible.
- Drop unnecessary capabilities.
- Use container and filesystem isolation.
- Keep runtime images minimal.
- Separate build, test, and production environments.
- Apply patching promptly for Python, OS, and third-party packages.
- Restrict access to production secrets and production data.


## Testing security

- Include tests for auth, authorization, input validation, and secret handling.
- Add negative tests for malformed and malicious inputs.
- Test that logs do not expose sensitive data.
- Verify that error paths fail safely.
- Scan dependencies and container images in CI.
- Treat security checks as release gates, not optional steps.


## Operational security

- Use role-based access controls for infrastructure and deployment systems.
- Apply least privilege to CI/CD systems and service accounts.
- Rotate credentials and revoke unused access.
- Monitor for suspicious behavior, failed logins, and unusual network activity.
- Maintain incident response procedures for leaked secrets or compromised dependencies.


## Review checklist

Before merging Python code, confirm:

- Inputs are validated.
- Secrets are not hardcoded.
- Dependencies are pinned and reviewed.
- Unsafe dynamic execution is avoided.
- File and network access are restricted.
- Errors do not leak sensitive information.
- Logging is redacted.
- Tests cover insecure paths and failure cases.
- Deployment runs with least privilege.


## Summary

Secure Python development depends on disciplined input validation, safe dependency management, careful handling of secrets, and least-privilege execution. Build security into code, tests, and deployment from the start rather than adding it later.

