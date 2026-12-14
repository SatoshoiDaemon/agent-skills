# Case 06: Accessible form and validation

## User request
Add a sign-up form with name, email, and password fields. Help users correct invalid values and preserve their entries.

## Observable acceptance
- Each field has a visible associated label, correct type, and appropriate autocomplete.
- Keyboard and browser autofill can complete the form; paste remains available.
- Invalid submission identifies each problem in text, associates errors with controls, and focuses or announces a useful summary.
- Errors are not announced prematurely or conveyed by color alone.
- Valid data submits once; pending, success, and failure states are clear and do not erase user input unexpectedly.

## Validation
Use keyboard, browser autofill, automated name/role/state checks, and manual screen-reader review. Exercise invalid, pending, failed, and valid submission. Do not require custom controls where native inputs suffice.

