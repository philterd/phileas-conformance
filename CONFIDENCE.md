# Confidence

The confidence each rules-based filter assigns to a match. A policy condition can
test it (`confidence > 0.8`), so implementations that assign different values
redact the same text differently.

The canonical value is what Phileas for Java assigns, because the other two were
ported from it. [Two values](#where-java-differed) are exceptions. `cases/confidence/` asserts each one. The values assume no
contextual term near the match: one raises the confidence by 0.05, and
`confidence/ssn-near-contextual-term` checks that.

Each implementation's value was measured on 2026-12-28, at the commits in the
[README](README.md#where-each-implementation-stands). `none` means the text was not
detected, which is a detection gap and not a different confidence.

| Type | Text | Setting | Canonical | Java | .NET | Python |
|---|---|---|---|---|---|---|
| `age` | `He is 47 years old` |  | 0.90 | 0.90 | 0.90 | 0.90 |
| `bank-routing-number` | `value 111000025 here` |  | 0.95 | 0.95 | 0.95 | 0.95 |
| `bitcoin-address` | `value 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa here` |  | 0.90 | 0.90 | 0.90 | 0.90 |
| `canada-sin` | `value 046-454-286 here` |  | 0.90 | 0.90 | 0.90 | none |
| `city` | `value Marrowick here` | term `Marrowick` | 1.00 | 1.00 | 1.00 | none |
| `county` | `value Thornwell here` | term `Thornwell` | 1.00 | 1.00 | 1.00 | none |
| `credit-card` | `value 4111111111111111 here` |  | 0.90 | 0.90 | 0.90 | 0.90 |
| `credit-card` | `ref-4111111111111111 here` |  | 0.60 | 0.60 | 0.60 | 0.60 |
| `credit-card` | `ref-4111111111111111-x here` |  | 0.50 | 0.50 | 0.50 | 0.50 |
| `currency` | `value $1,234.56 here` |  | 0.80 | 0.80 | 0.80 | 0.80 |
| `custom-dictionary` | `value Redwood here` | term `Redwood` | 1.00 | 1.00 | 1.00 | 1.00 |
| `custom-dictionary` | `value Redwod here` | term `Redwood`, fuzzy, `medium` | 0.70 | 0.70 | 0.70 | none |
| `custom-dictionary` | `value Redwod here` | term `Redwood`, fuzzy, `low` | 0.50 | 0.50 | 0.50 | none |
| `date` | `value 03-15-2026 here` |  | 0.75 | 0.75 | 0.75 | 0.75 |
| `date` | `value 3/15/26 here` |  | 0.75 | 0.75 | 0.75 | none |
| `date` | `value 3/2026 here` |  | 0.75 | 0.75 | none | none |
| `date` | `value March 15, 2026 here` |  | 0.75 | 0.75 | 0.75 | 0.75 |
| `dea-number` | `value AB1234563 here` |  | 0.90 | 0.90 | 0.90 | none |
| `device-identifier` | `Serial number: AB12345` |  | 0.90 | 0.90 | 0.90 | none |
| `drivers-license-number` | `value A1234567 here` |  | 0.50 | 0.50 | 0.50 | 0.50 |
| `ein` | `value 12-3456789 here` |  | 0.95 | 0.90 | 0.95 | 0.95 |
| `email-address` | `value jane@example.com here` |  | 0.90 | 0.90 | 0.90 | 0.90 |
| `financial-account` | `account number 884122107` |  | 0.90 | 0.90 | none | none |
| `first-name` | `value Zorvane here` | term `Zorvane` | 1.00 | 1.00 | 1.00 | none |
| `health-plan-member-id` | `Member ID: XYZ123456789` |  | 0.90 | 0.90 | 0.90 | none |
| `hospital` | `value Brindlewood Hospital here` | term `Brindlewood Hospital` | 1.00 | 1.00 | 1.00 | none |
| `iban-code` | `value GB82WEST12345698765432 here` |  | 0.90 | 0.90 | 0.90 | 0.90 |
| `id` | `value CASE-4821 here` | pattern `CASE-[0-9]{4}` | 0.90 | 0.90 | 0.90 | 0.90 |
| `ip-address` | `value 192.0.2.10 here` |  | 0.90 | 0.90 | 0.90 | 0.90 |
| `ip-address` | `value 2001:db8::1 here` |  | 0.90 | 0.90 | 0.90 | 0.90 |
| `itin` | `value 912-70-1234 here` |  | 0.90 | 0.90 | 0.90 | none |
| `mac-address` | `value 00:1A:2B:3C:4D:5E here` |  | 0.90 | 0.90 | 0.90 | 0.90 |
| `mbi` | `value 1EG4-TE5-MK73 here` |  | 0.90 | 0.90 | 0.90 | none |
| `medical-record-number` | `MRN 4455667` |  | 0.90 | 0.90 | 0.90 | none |
| `npi` | `value 1234567893 here` |  | 0.90 | 0.90 | 0.90 | none |
| `passport-number` | `value 912345678 here` |  | 0.55 | 0.55 | 0.55 | 0.55 |
| `phone-number` | `value (410) 555-0199 here` |  | 0.95 | 0.95 | 0.95 | 0.95 |
| `phone-number-extension` | `value x1234 here` |  | 0.75 | 0.75 | 0.75 | none |
| `section` | `a BEGIN x END b` | from `BEGIN` to `END` | 0.90 | 0.90 | 0.90 | none |
| `ssn` | `value 123-45-6789 here` |  | 0.90 | 0.90 | 0.90 | 0.90 |
| `ssn` | `ssn 123-45-6789` | contextual term near | 0.95 | 0.95 | 0.95 | 0.90 |
| `state` | `value Westmarch here` | term `Westmarch` | 1.00 | 1.00 | 1.00 | none |
| `street-address` | `value 123 Main Street here` |  | 0.85 | 0.85 | 0.85 | 0.85 |
| `surname` | `value Quillmarsh here` | term `Quillmarsh` | 1.00 | 1.00 | 1.00 | none |
| `tracking-number` | `value 1Z999AA10123456784 here` |  | 0.90 | 0.90 | 0.90 | 0.90 |
| `url` | `value https://www.example.com/path here` |  | 0.80 | 0.80 | 0.80 | 0.80 |
| `url` | `value https://www.example.com/path here` | `requireHttpWwwPrefix` off | 0.80 | 0.10 | 0.80 | 0.80 |
| `url` | `value www.example.com here` | `requireHttpWwwPrefix` off | 0.80 | 0.10 | 0.80 | none |
| `url` | `value example.com here` | `requireHttpWwwPrefix` off | 0.10 | 0.10 | 0.10 | none |
| `vin` | `value 1HGCM82633A004352 here` |  | 0.90 | 0.90 | 0.90 | 0.90 |
| `zip-code` | `value 21201 here` |  | 0.50 | 0.50 | 0.50 | 0.50 |
| `zip-code` | `value 21201-1234 here` | `requireDelimiter` on | 0.90 | 0.90 | 0.90 | 0.50 |

## Where Java differed

Two values were settled in philterd/phileas-conformance#7 against what Java assigned
at the commit measured above:

- **EIN: 0.95.** Java assigned 0.95 until philterd/phileas#390 made it 0.90. At 0.90 a
  condition such as `confidence > 0.9` leaves an EIN with no contextual term near it in
  the text.
- **A URL with a scheme or `www.`, with `requireHttpWwwPrefix` off: 0.80.** Java gave it
  the confidence of a bare host name. Turning the option off adds bare host names, and
  does not make a URL with a prefix weaker evidence.
