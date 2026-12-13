# Case 18: Experimental API unavailable

## User request
Use a proposed browser API to enhance this optional feature, but keep the core task working on browsers and devices where the API or model is unavailable.

## Observable acceptance
- The API's standardization/vendor status and current support are checked and labeled.
- Runtime feature presence, secure context, permission, hardware/model availability, and user activation are handled separately.
- Unsupported, denied, download-failed, and runtime-error states do not break the core task.
- Users can cancel long work and receive a clear fallback/unavailable state.
- The implementation does not ship as a universal requirement or claim interoperability it does not have.

## Validation
Test API absent, rejected initialization, denied permission, unavailable hardware/model, success, cancellation, and the fallback. Report tested browsers and source date. Accept a simpler non-API implementation if it satisfies the user outcome more reliably.

