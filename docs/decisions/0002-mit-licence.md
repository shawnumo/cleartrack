# 0002: Release under the MIT licence

- **Status:** Accepted (Milestone 1)

## Context

Week 2 covered permissive licences (MIT, Apache, BSD) and copyleft licences (GPL family, MPL, EPL).

## Decision

Use the **MIT licence**, and mark every source file with `SPDX-License-Identifier: MIT`.

## Why

- We want any university, public or private, to adopt and adapt ClearTrack, including inside their own closed systems. A permissive licence removes that barrier.
- MIT is short and easy for everyone on the team to understand.
- Django itself is BSD-licensed (permissive), so MIT is compatible with our main dependency.
- SPDX lines let licence scanners such as FOSSology identify the licence automatically.

## Alternatives considered

- **GPL-3.0 / AGPL-3.0:** would force universities that modify it to publish their changes. Good for keeping improvements open, but likely to put off institutions.
- **Apache-2.0:** adds an explicit patent grant; longer than we need for a student project.
