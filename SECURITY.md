# Security policy

## Supported versions

The `master` branch is supported. Security fixes are applied to the default
branch; there are no long-term support release lines.

## Reporting a vulnerability

Do not disclose security vulnerabilities in public GitHub issues.

Please report privately through GitHub's private security advisory workflow for
this repository when available, or contact the maintainer through the channels
listed on <https://github.com/hieudoanm>.

Include reproduction steps, affected commits, platform details, hardware/driver
context when relevant, and logs with secrets and personal data removed.

## Security posture

This project works with sensitive human neuroimaging data:

- it is not a medical device and produces no diagnostic or clinical output;
- no cloud account, telemetry, or hidden synchronization is required;
- subject-level data and identifying session notes must not be committed;
- exports should be shared only after consent, de-identification, and local
  review;
- dataset access must use official distribution channels and byte-capped
  manifests.

## Sensitive areas

Extra review is required for changes involving:

- hardware control, laser state, recording handoff, or kortex integration;
- persistence of human neuroimaging data;
- export formats and metadata completeness;
- dependency supply-chain changes;
- any future network, synchronization, authentication, or remote-access feature.
