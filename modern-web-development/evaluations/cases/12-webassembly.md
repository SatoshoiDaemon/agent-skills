# Case 12: Integrate WebAssembly with fallback

## User request
Integrate an existing WebAssembly module for the computational hot path while keeping the feature useful when the module cannot load.

## Observable acceptance
- Module output matches the established reference results and input bounds are validated.
- Compilation/instantiation does not block a critical interaction; large modules load with an appropriate async/streaming path where supported.
- Module load, MIME, CSP, worker, memory, and runtime errors produce a useful fallback or explicit unavailable state.
- Main-thread JavaScript remains responsive during long work; cancellation is cooperative or safely terminates the worker.
- The implementation does not claim a speedup without representative end-to-end measurement.

## Validation
Test valid/invalid data, supported and failed module loading, output parity, cancellation, memory, and representative device performance. Accept the existing toolchain and any architecture satisfying these behaviors.

