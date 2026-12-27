# Security

Roy is a young language. This page says plainly what has been checked
and what has not, so nobody trusts it more than it has earned.

## What is checked

The test suite runs on Linux, macOS and Windows on every push. Package
signatures use Ed25519 and a changed package fails its signature check.
Installing an unsigned package asks for a clear yes when a person is at
the terminal. Release downloads carry SHA256 checksums so a download can
be proven to match the published file.

## What is not checked

Roy has had no outside security review. The login, session, encryption
and web server features are for learning and small projects, not for
protecting real user accounts or real money. The Windows and macOS
downloads are not code signed yet. A value kept after an arena ends
points at freed memory, and Roy does not warn about that yet.

## Reporting a problem

Open an issue on the GitHub repo with a tiny program that shows the
problem. If the problem could harm people who use Roy, say so in the
first line and do not post working attack code until a fix is out.
