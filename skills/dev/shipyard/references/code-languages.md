# Language standards

Extensions to [code.md](code.md) for the languages Shipyard projects
commonly use. The project's own formatter, linter, and stated rules win;
these fill the silence. A language not listed here follows code.md alone
until a project records its own extension beside its verify guide.

## TypeScript / JavaScript

- `strict` type checking stays on; `any` needs a comment naming why the
  type cannot be expressed, and `unknown` with a narrowing check is
  preferred at boundaries.
- External data (network, storage, environment) is parsed into a typed
  shape at entry; assertions (`as`) do not substitute for parsing.
- Discriminated unions over optional-field bags: a state that cannot
  occur is not representable.
- Async functions either await, return, or explicitly void a promise;
  floating promises are findings. Errors propagate with context, not
  console output.
- No default exports where the codebase uses named ones; module
  boundaries follow the package's existing seams.
- Branded types for identifiers that must not mix (user IDs, order IDs,
  currency amounts); a raw `string` or `number` crossing a boundary
  with a meaning attached gets a brand or a wrapper.
- Exhaustiveness is checked, not hoped for: switches over unions end in
  a `never` assertion so a new variant fails compilation at every site
  that must handle it.
- Generics earn their parameters: a type parameter used once is a
  concrete type wearing a costume.

## Go

- Errors are wrapped with context (`%w`) or handled; discarding an error
  with `_` needs a comment proving it cannot matter.
- Interfaces are defined by the consumer and kept small; a constructor
  returning an interface needs a second implementation or a test seam to
  justify it.
- Goroutines have an owner, a stop path, and a bounded lifetime; a
  goroutine started without a way to end is a finding.
- Context flows as the first parameter and is never stored in a struct.
- Table-driven tests for case matrices; test helpers call `t.Helper()`.

## Python

- Type annotations on public functions; `Any` follows the same rule as
  TypeScript's `any`.
- Mutable default arguments and bare `except:` are findings. Exceptions
  are caught at the layer that can act on them.
- Dataclasses or typed structures over loose dictionaries crossing
  function boundaries.
- No import-time side effects beyond definitions; entry points guard
  with `if __name__ == '__main__':`.

## Swift

- Value types by default; reference types earn their place with shared
  identity or lifetime needs.
- Force unwraps and force casts need a comment proving the invariant, or
  they are findings.
- Concurrency boundaries are explicit: `@MainActor` for UI state,
  `Sendable` checked rather than assumed, no unstructured tasks without
  an owner.
- Errors are typed enums at module boundaries, not strings.

## Rust

- `unwrap`/`expect` outside tests need a comment proving the invariant;
  library code propagates with `?` and typed errors.
- Ownership first: clone to satisfy the borrow checker only when the
  clone is measured or obviously cheap, and say which.
- `unsafe` blocks carry a safety comment stating the invariant the
  caller or the block upholds; a missing comment is a finding.
