# Security policy

Security fixes target the current `main` branch. There are no supported release branches yet.

## Report a problem privately

Use [Report a vulnerability](https://github.com/SoubhagyaJain/Edu-production-/security/advisories/new). Include the commit, operating system, Python and FFmpeg versions, expected behavior, observed impact and a minimal synthetic input. Keep credentials, real student data, private media and unredacted logs out of reports. Avoid public disclosure until the issue has been assessed and a fix is available.

## Operating boundaries

- Run trusted source from a reviewed checkout with an unprivileged account. Only use an absolute `STUDIO_SKILLS` path for companion scripts you trust. Set it to `builtin` to disable external skill loading.
- Use a fresh local production directory. Inspect externally supplied files and archives before use. Treat scripts, metadata and document text as data. Never run attached code. Keep Python, FFmpeg, PDF parsers and the operating system patched.
- The URL reader checks addresses and redirects. It is a desktop tool, without process isolation or protection against all network races. Avoid using it as a web service or exposing internal networks to untrusted URLs. Prefer local inputs when handling sensitive material.
- Review files before sharing. Generated bundles contain scripts, source citations, captions, graphics and audio. Git ignore patterns help prevent mistakes, but do not inspect content or remove previously tracked files.
- Setup fetches binary packages and, by default, speech assets from external hosts. Weight checksums live in [bootstrap.py](bootstrap.py). Stop on a mismatch. Use `--no-weights` for the offline test path after dependencies are installed.

## Contributor checks

Run the checks in [CONTRIBUTING.md](CONTRIBUTING.md). When a credential is exposed, revoke or rotate it promptly and notify the maintainer privately. Removing a file in a later commit leaves earlier copies accessible.
