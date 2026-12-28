# Case format and consumption

Status: draft for review.

## Scope

Rules-based filters: regex, validator, and dictionaries whose terms are supplied
inline in the policy, and which pages of a redacted PDF keep their text. Out of
scope:

- **Image output, and the appearance of a PDF page.** PDF cases check a page's
  extracted text and nothing else.
- **Model-backed filters** (PhEye), whose output moves with model versions.
- **The contents of a bundled dictionary.** A case like "Fayette is a county"
  asserts a word list shipped inside an implementation, not filter behaviour, and
  each implementation ships its own. Phileas makes this concrete: its test
  resources include fixture copies of `surnames.txt` and friends that shadow the
  production lists, so the same policy and input give different spans depending
  on the classpath.
  The dictionary-backed filters themselves are in scope, on the same footing as a
  custom dictionary, wherever the policy carries its own `terms`. The cases under
  `cases/first-name/`, `cases/surname/`, `cases/city/`, `cases/county/`,
  `cases/state/` and `cases/hospital/` supply their terms that way, and each of
  those types also asserts that a term from the bundled list is left alone.
  Their terms are invented rather than real names, so that a term cannot also be
  sitting in the list an implementation bundles.
- **Filters that exist in only one implementation** (physician name), which
  cannot be a parity claim.

## Binding point

Cases bind to each implementation's plain-text filter service, not to individual
filter classes, whose constructors differ too much to share cases across. PDF
cases bind to the PDF filter service instead.

| | call | spans |
|---|---|---|
| Java | `PlainTextFilterService.filter(policy, context, input)` | `getExplanation().appliedSpans()` |
| Python | `FilterService.filter(policy, context, document_id, text)` | `.spans` |
| .NET | `FilterService.Filter(...)` returning `TextFilterResult` | `.Spans` |

The signatures are close but not identical. Java takes no document id at this
layer, so the corpus does not carry one. Java splits applied from identified
spans while the other two return a single list, so the corpus asserts one list
and the Java loader uses `appliedSpans()`, which matches the others.

All three deserialize the same Policy JSON, so `policies/*.json` are consumed
unmodified by each. That shared policy schema is what makes the corpus possible.

## Case file

A file groups cases that share a policy.

```json
{
  "schema": 1,
  "policy": "policies/age-redact.json",
  "tags": [
    "regex",
    "age"
  ],
  "cases": [
    {
      "id": "age/separator-colon",
      "text": "Patient age: 55 presented today.",
      "expect": {
        "spans": [
          {
            "start": 8,
            "end": 15,
            "type": "age",
            "text": "age: 55"
          }
        ]
      },
      "rationale": [
        "'age:' with a colon separator is a common EHR field label, so it is age data and must be redacted.",
        "No implementation detects it today: phileas accepts only whitespace between the keyword and the value. See philterd/phileas#332."
      ],
      "since": "0.1.0"
    }
  ]
}
```

### Fields

| field | required | notes |
|---|---|---|
| `id` | yes | Globally unique and permanently stable. Baselines reference it. Never renumber or rename, retire instead. |
| `text` | yes, unless `document` | The input document. |
| `document` | no | A PDF to filter in place of `text`, relative to the corpus root (see below). |
| `policy` | file or case | Path to a policy JSON, relative to the corpus root. |
| `expect.pages` | with `document` | Every page of the PDF output, in order. Used alone. |
| `expect.spans` | yes, unless `refused` or `pages` | Exhaustive, sorted by `start`. |
| `expect.refused` | no | `true` when the policy must be refused. Used alone (see below). |
| `expect.filtered_text` | no | Only for deterministic strategies (see below). |
| `rationale` | yes | Why this is correct behavior, not what one implementation happens to do. |
| `since` | yes | Corpus version that introduced the case. |
| `tags` | no | Descriptive only; no tooling selects on them yet. |

### Span object

Mirrors the `Span` model, which is already near-identical in all three
implementations (`character_start`, `character_end`, `filter_type`, `text`,
`replacement`, `ignored`, `applied`).

| field | required | notes |
|---|---|---|
| `start` | yes | Character offset, half-open `[start, end)`. |
| `end` | yes | |
| `type` | yes | Canonical wire name from `FilterType`: `age`, `ssn`, `email-address`, `drivers-license-number`, `id`, and so on. Not the Java enum constant. |
| `confidence` | no | The span's confidence, compared to two decimal places. |
| `text` | yes | The matched substring. Redundant with the offsets by design: it makes failure diffs readable and catches off-by-one independently. |

`expect.spans` is exhaustive on purpose. Roughly half the parity problem is
over-detection, and a "contains" assertion would never catch it.

A span may also state a `confidence`. It is optional: the cases in
`cases/confidence/` have it, one or more for each filter except `ein`, whose value
is not settled (see [CONFIDENCE.md](CONFIDENCE.md)), and the rest leave it
out so that a change to one pattern's confidence fails one case rather than many.
Compare it to two decimal places (a difference under 0.005 is equal), because
implementations add and subtract confidences in floating point. A contextual term
near a value raises its confidence, so the text of these cases has none unless the
case is about that.

There is no per-case `context`. It was drafted and then dropped: nothing asserted
it, so it would have been a field a case author could set and silently have
ignored. Add it back alongside a loader that honours it, not before.

There is no `ignored` field. A span suppressed by the policy's `ignored` or
`ignoredPatterns` is dropped rather than applied, so it never reaches the applied
span list the corpus binds to. Cases covering ignore rules assert an empty span
list plus an unchanged `filtered_text`, which is the observable contract.

### Refused policies

A policy that cannot be applied as written must be refused, not applied in part:
a condition that is ignored, or read as always true, redacts the wrong values
without a sign. A case for one has `"expect": { "refused": true }` and nothing
else. It passes when the implementation raises an error, either when it loads the
policy or when it filters `text`, because implementations check policies at
different points. It fails when the filter returns a result. The error's type and
message are not compared.

### PDF documents

A case with a `document` checks the PDF filter service. Output bytes differ between
renderers, so it asserts properties of each output page, never bytes:

```json
"document": "documents/pdf/two-clean-pages.pdf",
"expect": { "pages": [ { "rasterized": true }, { "text": "Nothing sensitive here." } ] }
```

- `pages` lists every output page in order, so its length is the page count.
- `{ "rasterized": true }`: the page has no extractable text.
- `{ "text": "..." }`: the page keeps its text, which equals this once trimmed and
  with each run of whitespace collapsed to one space.

An empty text layer does not show that a rasterized page's picture is redacted.
The corpus cannot check that, so each implementation's own tests must.

The documents are written by `scripts/generate_pdfs.py` and hold only invented
text. To add one, add it to the script and run it. `scripts/generate_pdfs.py
--check`, which CI runs, fails if a document does not match the script.

An implementation that does not redact PDFs skips these cases.

### Patterns that need a contextual term or cue word

Some patterns count only when a contextual term or cue word is near them,
because their bare shape also matches ordinary text: Cisco and unseparated MAC
addresses, older and next generation passport numbers, some printed tracking
number forms, and every value of the cue-word filters. For each such pattern,
add a pair of cases: the value with the term, detected, and the same value in a
similar sentence without it, not detected. Name them so the pair is obvious, such
as `mac-address/cisco-with-contextual-term` and
`mac-address/cisco-without-contextual-term`.

A change that adds or drops the requirement changes what is redacted, and only
the pair catches it in both directions: the case with the term fails if the
pattern stops matching, and the case without it fails if the pattern starts
matching everywhere.

## Determinism tiers

Detection is always asserted. Replacement is asserted only where reproducible,
via `expect.filtered_text`, which every implementation exposes
(`getFilteredText()`, `.filtered_text`, `.FilteredText`).

Deterministic, may be asserted: `REDACT` (with any `redactionFormat`), `MASK`,
`STATIC_REPLACE`, `TRUNCATE`, `TRUNCATE_TO_YEAR`, `ABBREVIATE`, `LAST_4`,
`ZERO_LEADING`, `HMAC_SHA256_REPLACE` (with the key in the policy),
`HASH_SHA256_REPLACE` without `salt`, and `SHIFT` with fixed `shiftDays`,
`shiftMonths`, and `shiftYears` or with `shiftKey`.

`SAFE_HARBOR` depends on the ZIP code population data an implementation
bundles, which differs by census. It is asserted exactly only for three-digit
prefixes that are on the same side of the 20,000 threshold in both the 2000
and 2020 census, so the case does not depend on which data an implementation
ships. The same applies to a `population` condition.

Not asserted as exact text, and asserted by property instead:

- `RANDOM_REPLACE`, which is not reproducible, except `FROM_LIST` with a
  single candidate, which has only one possible output.
- `HASH_SHA256_REPLACE` with `salt`, which salts each value at random.
- `SHIFT` with `shiftRandom`, which draws the shift at random.
- `RELATIVE`, which words a date relative to the current date ("61 years 9
  months ago"), so its output changes as time passes.

Dates in cases use four-digit years. The date strategies read a two-digit year
against the current year, so a case with one could change meaning over time.

`MAP_REPLACE` is asserted exactly for the paths that are reproducible: a value
present in the policy's inline lookup table is replaced by exactly that entry,
and a value absent from it falls through to the configured `fallbackStrategy`.
Only the generator fallback, which invokes a named generator for a value absent
from the table, is not reproducible and must not be asserted as exact text.

**Encrypting strategies are asserted by property instead.** Measured against
phileas: `CRYPTO_REPLACE` produces different ciphertext on every call, even for
the same value in the same document with a pinned key and IV, so no exact
assertion is possible even within one implementation. `FPE_ENCRYPT_REPLACE` is
deterministic and format preserving, but whether two implementations produce the
same ciphertext depends on their FF3 parameters, which is a portability question
the corpus should not prejudge.

So a case may carry `expect.properties` instead of `expect.filtered_text`.
Detection is still asserted exactly; only the replacement text is described by
property:

| property | meaning |
|---|---|
| `original-absent` | no matched value survives anywhere in the output |
| `replacement-differs` | every replacement differs from the value it replaced |
| `format-preserved` | each replacement has the same length and the same character-class shape, digit for digit and letter for letter, with other characters unchanged in place |
| `consistent-within-document` | equal values receive equal replacements |
| `distinct-values-differ` | different values receive different replacements |

`original-absent` is the safety-critical one: it holds for every encrypting
strategy and is the property a redaction tool cannot be allowed to break.

## Baselines

The corpus is retrofitted onto implementations that already disagree, so it will
not pass everywhere on day one. A baseline records which cases one implementation
does not yet pass.

**A baseline lives in the implementation it describes, not here**, because it
describes that implementation's current state rather than the corpus. Keeping
them here would make a contributor who fixes a filter open a second pull request
against this repository just to delete a line about the one they fixed.

```json
{
  "schema": 1,
  "implementation": "phileas-python",
  "corpus_version": "0.1.0",
  "known_failures": [
    {
      "id": "age/word-form-hyphenated",
      "reason": "not-implemented",
      "issue": "https://github.com/philterd/phileas-python/issues/123",
      "note": "AgeFilter has no NUMBER_WORD pattern."
    }
  ]
}
```

`reason` is one of `not-implemented`, `divergent-behavior`, `wontfix`; `issue` is
required for the first two. A filter an implementation does not have yet is an
ordinary `not-implemented` entry rather than a separate skip mechanism, so the
gap stays visible.

See [CONSUMING.md](CONSUMING.md) for the rules a loader applies to these entries
and where each implementation keeps its file.
