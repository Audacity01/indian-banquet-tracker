# Security policy

Only the latest release (the `main` branch) is supported.

Please report a vulnerability privately through GitHub's
[private vulnerability reporting](https://github.com/Audacity01/indian-banquet-tracker/security/advisories/new),
not in a public issue. I aim to reply within a week.

Note that the app has no authentication by design: it is a local demo, and Docker Compose binds every port to
127.0.0.1. "Anyone who can reach the API can change data" is a known limitation, not a vulnerability; anything
that breaks out of that boundary (for example, a way to reach the database or the host) is in scope.
