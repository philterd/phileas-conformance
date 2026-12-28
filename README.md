# Phileas conformance corpus

Language-neutral test cases that every [Phileas](https://github.com/philterd/phileas)
implementation runs against its own filter service, so the Java, Python, and .NET
implementations cannot drift apart unnoticed.

```
cases/        the corpus, one directory per filter or cross-cutting category
policies/     Phileas policy JSON, referenced by cases
documents/    invented PDFs, referenced by the PDF cases
schema/       JSON Schema for a case file
scripts/      the corpus validator, the generator for documents/, and the release publisher
```

The corpus is plain data and carries no logic. Implementations do not clone this
repository: they fetch it at a pinned tag and run it after their own build
passes, so nothing in their build files refers here. The code that walks cases,
calls the filter service, and compares spans lives in each implementation,
because it has to touch that implementation's API.

Each implementation keeps its own unit tests. Those cover internals the corpus
cannot reach from the service boundary.

## Where each implementation stands

Measured on 2026-12-28 on this corpus (version 0.2.0, before its release), with
each implementation at the commit shown. The 5 PDF cases are not included.

| Implementation | Commit | Cases passed | Loader | Pinned corpus | Cases in its baseline |
|---|---|---|---|---|---|
| [phileas](https://github.com/philterd/phileas) (Java) | `93059efc` | 1158 of 1276 | Yes, run in CI | `2d63265`, 734 of 734 pass | 0 |
| [phileas-dotnet](https://github.com/philterd/phileas-dotnet) | `bc40970` | 966 of 1276 | Not yet (philterd/phileas-dotnet#162) | None | None |
| [phileas-python](https://github.com/philterd/phileas-python) | `fb14679` | 635 of 1276 | Not yet (philterd/phileas-python#103) | None | None |

The corpus also holds cases for formats no implementation detects yet, so a new
case can lower a number without anything having changed in the implementation.
The .NET and Python numbers come from a one-off script that compares spans,
filtered text, and confidence, not from a loader in those repositories. .NET ran
without its policy schema validation, whose schema is older than some of the
policies here. In Python, some cases fail only because a span has another type
name.

## When to use this repository

Use it to validate any PII redaction tool, not only Phileas. If you are
contributing to or developing against Phileas, it tells you whether an
implementation has drifted from the others. If you build a different redaction
tool, it gives you an independent body of detection cases with the reasoning for
each one written down, which is otherwise tedious to assemble and easy to bias
toward whatever your own tool already does.

## What this repository is not

This is not a corpus of medical, legal, or other industry data. It is a
collection of synthetic PII created to test PII redaction systems.

## What is covered

| Type | Detects |
|---|---|
| `age` | Ages in numeric, abbreviated and spelled-out forms, and as a labelled field |
| `bank-routing-number` | US ABA routing numbers, checksum validated |
| `bitcoin-address` | Base58 Bitcoin addresses |
| `canada-sin` | Canadian Social Insurance Numbers, Luhn validated |
| `city` | Cities, from a term list supplied in the policy |
| `county` | Counties, from a term list supplied in the policy |
| `credit-card` | Card numbers for the major issuers, Luhn validated |
| `currency` | Monetary amounts by symbol, ISO code or currency name, including non-US conventions |
| `custom-dictionary` | Terms supplied inline in the policy, matched exactly or fuzzily |
| `date` | Dates in numeric, slash, dot, ISO and month-name forms |
| `dea-number` | US Drug Enforcement Administration registration numbers, check digit validated |
| `device-identifier` | Medical device serial numbers after a cue word, and GS1 and HIBCC unique device identifiers by their check character |
| `drivers-license-number` | US driver's license numbers |
| `ein` | US Employer Identification Numbers |
| `email-address` | Email addresses, including the awkward but valid forms |
| `financial-account` | Bank, brokerage, and loan account numbers after a cue word |
| `first-name` | Given names, from a term list supplied in the policy, matched exactly or fuzzily |
| `health-plan-member-id` | Health plan member and subscriber IDs after a cue word |
| `hospital` | Hospital names, including multi-word names, from a term list supplied in the policy |
| `iban-code` | International Bank Account Numbers, spaced or unspaced |
| `id` | Identifiers matching a regex supplied in the policy |
| `ip-address` | IPv4 and IPv6 addresses |
| `itin` | US Individual Taxpayer Identification Numbers |
| `mac-address` | MAC addresses, colon or hyphen separated, and Cisco and unseparated forms near a contextual term |
| `mbi` | Medicare Beneficiary Identifiers, grouped or not |
| `medical-record-number` | Medical record numbers after a cue word |
| `npi` | US National Provider Identifiers, check digit validated |
| `passport-number` | US passport numbers, with a cue word where the shape also fits order and reference codes, and other countries' passport numbers after a cue word |
| `phone-number` | US phone numbers, with or without punctuation and extensions |
| `phone-number-extension` | Extensions written on their own |
| `section` | Everything between a start and end marker given in the policy |
| `ssn` | US Social Security numbers, including invalid ranges that must not match |
| `state` | Full state names, from a term list supplied in the policy |
| `street-address` | US street addresses, with directionals and secondary units |
| `surname` | Family names, from a term list supplied in the policy, exactly, fuzzily, or requiring a capital |
| `tracking-number` | UPS, USPS and FedEx shipment tracking numbers |
| `url` | URLs with and without a scheme, including IP and IPv6 hosts |
| `vin` | Vehicle Identification Numbers, check digit validated |
| `zip-code` | US ZIP and ZIP+4 codes |

Cases also cover behaviour that is not tied to one type: documents containing
several types at once, policy conditions and ignore rules, filter options,
replacement strategies and their options, encrypting and random strategies
asserted by property, the post-filter and splitting settings in a policy's
`config`, policies that must be refused, the confidence each filter assigns, and
which pages of a redacted PDF keep their text.

The dictionary-backed types (first name, surname, city, county, state, hospital)
are covered only where the policy supplies its own `terms`. No case depends on
the word list an implementation bundles, because those lists differ between
implementations and a case asserting one would be asserting a shipped file
rather than detection. Each of those types also carries a case putting a term
from the bundled list in the text and asserting it is left alone.

## Using it with other tools

Nothing about a case is specific to Phileas: each one asserts an input document
and the spans that should be found in it, by offset, type and text, which any PII
redaction tool can be measured against. What is Phileas-shaped is `policies/`,
for which another tool substitutes its own configuration, and the `filtered_text`
most cases also assert, which embeds Phileas's replacement format. Because every
case carries a `rationale` for why its expectation is correct rather than what
one implementation happens to do, the corpus reads as a specification of PII
detection rather than a description of Phileas.

## Published releases

Each release is also published as static files, from the first release after
0.1.0, so a tool can read the cases over HTTPS without cloning this repository:

```
https://philterd.github.io/phileas-conformance/index.json
https://philterd.github.io/phileas-conformance/vX.Y.Z/manifest.json
https://philterd.github.io/phileas-conformance/vX.Y.Z/cases/<type>/<file>.json
https://philterd.github.io/phileas-conformance/vX.Y.Z/policies/<file>.json
https://philterd.github.io/phileas-conformance/vX.Y.Z/documents/pdf/<file>.pdf
https://philterd.github.io/phileas-conformance/vX.Y.Z/corpus.zip
https://philterd.github.io/phileas-conformance/vX.Y.Z/corpus.zip.sha256
```

`index.json` lists the releases, the latest one, and each zip's SHA-256.
`manifest.json` lists a release's case files, with the type and number of cases in
each. A published release never changes. Any web page can fetch the files, since
GitHub Pages allows every origin.

A build can still pin a commit instead (see [CONSUMING.md](CONSUMING.md)).

## Validating

```sh
pip install -r scripts/requirements.txt
python scripts/validate.py
python scripts/generate_pdfs.py --check
```

Checks the case files against `schema/case.schema.json` plus the constraints a
schema cannot express, such as span offsets actually indexing the text they
claim. Runs on every push and pull request.

Whether an implementation *passes* the corpus is checked in that implementation's
own repository, not here.

## Reference

- [SCHEMA.md](SCHEMA.md): scope, case format, determinism tiers, baselines
- [CONFIDENCE.md](CONFIDENCE.md): the confidence each filter assigns
- [CONSUMING.md](CONSUMING.md): what an implementation must do to run the corpus

## License

Copyright 2026 Philterd, LLC.

Licensed under the Apache License, Version 2.0. See [LICENSE](LICENSE) for details.

"Phileas" and "Philter" are registered trademarks of Philterd, LLC.
