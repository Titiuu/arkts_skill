# Enumerations

Model a fixed set of related choices with `enum`.

An enumeration defines a type whose values come from a known, limited set of members. Enums make code easier to read than scattered numeric constants or repeated string literals because each case receives a descriptive name and belongs to an explicit type.

Enums are a good fit when the set of valid values is closed and stable. Instead of passing raw numbers or strings around, the code can name each case directly and let the type system enforce that only the intended values are used.

## Declaring an Enumeration

Use the `enum` keyword to declare an enumeration:

```typescript
enum Direction {
  Up,
  Down,
  Left,
  Right
}
```

Each member is accessed through the enum type:

```typescript
let heading: Direction = Direction.Up;
```

The type `Direction` now documents that only these four values are valid.

## Why Enums Help

Enums are useful because they make code say *what a value means*, not just *what its raw representation is*.

Compare:

```typescript
enum Status {
  Ready,
  Running,
  Completed
}

let current: Status = Status.Ready;
```

This is usually clearer than:

```typescript
let currentStatus: number = 0;
```

With the enum version, the reader does not need to remember what `0` means.

## Numeric Enumerations

If you do not assign explicit values, numeric members are given sequential values:

```typescript
enum Status {
  Ready,
  Running,
  Completed
}
```

This is often enough when the numeric values themselves are not important and only the named cases matter.

You can also assign explicit numeric values:

```typescript
enum HttpStatus {
  Ok = 200,
  NotFound = 404,
  InternalError = 500
}
```

Explicit numeric values are useful when the enum corresponds to:

- an external protocol
- stored data
- operating-system constants
- network status codes

## String Enumerations

Use string-valued members when the textual representation matters:

```typescript
enum Theme {
  Light = 'light',
  Dark = 'dark',
  System = 'system'
}
```

String enums are often a good choice for:

- user preferences
- serialized configuration
- logs and diagnostics
- UI state values

String members can also make debugging easier because the values remain readable when printed.

## Using Enumerations in Variables and Properties

Enums work naturally in variables, class properties, and collections:

```typescript
class DownloadTask {
  state: Status = Status.Ready;
}

let themes: Theme[] = [Theme.Light, Theme.Dark];
```

This is useful when the state space should remain small and explicit.

A property typed as an enum clearly communicates that only the declared cases are allowed.

## Using Enumerations in Functions

Enums work naturally as parameter and return types:

```typescript
function isFinished(status: Status): boolean {
  return status === Status.Completed;
}

function defaultTheme(): Theme {
  return Theme.System;
}
```

This makes APIs self-documenting and keeps invalid values out of the function body.

Enums are especially good in function signatures when:

- the valid values are part of the API contract
- several call sites share the same choice set
- the function logic branches on a known set of cases

## `switch` with Enumerations

Enums are especially useful in `switch` statements:

```typescript
function describeDirection(direction: Direction): string {
  switch (direction) {
    case Direction.Up:
      return 'Move upward';
    case Direction.Down:
      return 'Move downward';
    case Direction.Left:
      return 'Move left';
    case Direction.Right:
      return 'Move right';
    default:
      return 'Unknown';
  }
}
```

This pattern is easier to read than a series of unrelated numbers or strings because each branch names the meaning directly.

Another example:

```typescript
function describeStatus(status: Status): string {
  switch (status) {
    case Status.Ready:
      return 'Ready to start';
    case Status.Running:
      return 'In progress';
    case Status.Completed:
      return 'Finished';
    default:
      return 'Unknown';
  }
}
```

## Enumerations and Stored Data

Enums can be used to model finite state in classes:

```typescript
class Player {
  state: Status = Status.Ready;

  start(): void {
    this.state = Status.Running;
  }

  finish(): void {
    this.state = Status.Completed;
  }
}
```

This is often better than:

- raw numeric flags
- repeated string literals
- several loosely related booleans

If an object has a clearly bounded state machine, an enum is often a natural representation.

## Choosing Between Enums and String Literals

Use an enum when:

- the valid values are fixed and part of the API
- several places in the code share the same choice set
- the code benefits from a named type
- you want one authoritative definition of the cases

Use plain string literals when the values are ad hoc or local to one small piece of code.

For example, an enum is a good choice for:

- download state
- user role
- UI theme
- protocol status code

An enum is a poor choice when:

- the set of values is open-ended
- values come from user input without a fixed closed list
- the values are only used once in a tiny local context

## Designing Good Enums

Good enums usually have:

- a small number of clearly named members
- members that belong to one conceptual domain
- stable meanings across the codebase
- values that do not need runtime mutation

If the value needs attached mutable state or complex behavior, a class is usually a better fit.

## ArkTS Restrictions That Affect Enumerations

ArkTS keeps enum syntax close to TypeScript, but some advanced TypeScript patterns should not be used:

- enum members should be initialized only with compile-time expressions
- all explicitly set enum initializers should be of the same type
- enum declaration merging is not supported
- dynamic enum construction is not part of ArkTS style

### Keep Member Values Simple and Stable

This style is safe and explicit:

```typescript
enum Size {
  Small = 1,
  Medium = 2,
  Large = 3
}
```

And this style is also clear:

```typescript
enum Environment {
  Dev = 'dev',
  Test = 'test',
  Prod = 'prod'
}
```

Avoid mixing member value types or relying on runtime-computed values for enum members.

### Do Not Merge Enum Declarations

Keep each enum compact and complete in one place:

```typescript
enum Role {
  Guest = 'guest',
  Member = 'member',
  Admin = 'admin'
}
```

Do not split one enum across multiple declarations.

These restrictions keep enums simple, readable, and reliable as fixed sets of named values.

For branching logic with enums, see `control-flow.md`. For storing enum values in classes, see `properties.md`.
