# `generate` module

Generate or refresh documentation from structured sources only when the source
and output ownership are clear. Supported ecosystems may include OpenAPI,
AsyncAPI, JSON Schema, TypeDoc, JSDoc, Rustdoc, Python docstrings, CLI help,
configuration schemas, and package metadata; use the project's actual tool and
version.

Before generation, locate source files, generator version/options, target path,
manual extensions, and CI command. Validate the source contract, regenerate
through the project command, inspect the diff, and check links and renderer
output. Update source files when the correct change belongs in source; never
hand-edit generated artifacts. If a generator cannot express useful narrative,
add a separate maintained guide and link to the reference.

Keep one declared source of truth. A generated file should identify its source
and editing instruction when the consumer could otherwise edit the wrong file.
Do not regenerate the whole site if the request concerns a small structured
artifact and the build has meaningful side effects.
