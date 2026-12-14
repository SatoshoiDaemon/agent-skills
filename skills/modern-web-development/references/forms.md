# Forms, validation, autofill, and credentials

Forms are an interface between a person, browser, assistive technology, password manager, and server. Preserve that ecosystem by starting with native controls and visible labels.

## Structure and autocomplete

Associate each control with a persistent visible label. Group related controls with fieldset and legend. Use the correct input type, name, required/min/max/pattern constraints, autocomplete token, and inputmode. Autocomplete tokens should describe the field's purpose (name, email, address, username, current-password, new-password, one-time-code, cc-number, and related tokens); do not disable autofill to force a visual design. Test autofill and password manager behavior in target browsers.

Use inputmode to hint a virtual keyboard when a text input has a narrower expected format; it does not validate the value. Let users paste and use assistive input. Preserve native select, checkbox, radio, range, and date/time semantics unless the user requirement justifies recreating them.

## Validation and errors

Use constraint validation for straightforward constraints. Server validation remains authoritative. On failure, identify the field in text, explain how to fix it, associate the message with the control, and set aria-invalid only when the state is actually invalid. Focus the first error or an error summary according to task complexity. Keep submitted values and avoid clearing valid user work.

Do not announce an error before the user has interacted unless submission reveals it. Keep visual and programmatic state synchronized. A live region can announce a concise summary when it is inserted/updated; avoid making every keystroke noisy. Inline messages should be linked through aria-describedby and remain visible in the accessibility tree. Error color alone is insufficient.

For asynchronous validation, debounce where appropriate, cancel stale checks, show pending state, and avoid announcing out-of-order responses. For IME composition, do not treat Enter during composition as a submit action. For submit, prevent duplicate requests and expose busy/success/failure results without losing focus context.

## Credentials and sensitive data

Use semantic autocomplete for username/password and new password. Let password managers suggest and fill credentials. Prefer passkeys/WebAuthn when the product supports them; preserve fallback and recovery paths. OTP should accept paste and platform autofill. Do not turn credential collection into an inaccessible custom widget.

Payment and personal data forms need strict transport, server-side validation, data minimization, and compliance review. Avoid storing secrets in localStorage or logging values. Use a payment provider's hosted/tokenized controls when the product's security boundary requires it; a visually native field is not automatically a safe payment architecture.

## Custom controls

If replacing a control is necessary, reproduce its complete behavior: accessible name, role/state/value, keyboard support, focus indication, form submission, reset, disabled/read-only behavior, error state, mobile input, and high-contrast appearance. Prefer styling native controls, accent-color, appearance, or supported customizable-select features first. Test with actual browsers, keyboard, touch, autofill, and at least one relevant screen reader.

