# Type Casting

Narrow or convert values when a more specific type is required.

Type casting in ArkTS should be used carefully. The goal is not to bypass the type system, but to express knowledge that the program genuinely has about a value. ArkTS keeps casting syntax and narrowing rules narrower than TypeScript, which encourages explicit checks and clear data flow.

In practice, most "casting" work in ArkTS is really *type narrowing*: the program checks what a value is, and then a smaller, more precise type becomes valid in that branch. This chapter focuses on the patterns that ArkTS supports well and that fit its explicit style.

## Using `as`

ArkTS supports `as T` for explicit casting:

```typescript
let value: Object = 'hello';
let text: string = value as string;
console.info(text.toUpperCase());
```

Use `as` only when you know the runtime value is compatible with the target type.

Good uses of `as` include:

- narrowing after a trustworthy runtime check
- refining a broad declared type to the specific type a branch has established
- expressing information that is already guaranteed by the surrounding logic

## Casting Is Not a Substitute for Good Types

If many casts are needed, the underlying types are often too vague:

```typescript
class Message {
  text: string;

  constructor(text: string) {
    this.text = text;
  }
}
```

It is usually better to improve the API, class hierarchy, or interface design than to keep adding `as` everywhere.

Prefer:

- explicit interfaces
- clear class hierarchies
- nullable checks
- `instanceof` for reference types

Overuse of `as` usually signals that the code should be redesigned.

## Narrowing with `instanceof`

`instanceof` checks whether a reference value is an instance of a class:

```typescript
class Animal {}

class Cat extends Animal {
  meow(): void {
    console.info('meow');
  }
}

function speak(animal: Animal): void {
  if (animal instanceof Cat) {
    animal.meow();
  }
}
```

Inside the guarded branch, ArkTS narrows the type to `Cat`.

This pattern is especially useful when a parameter or field can hold one of several class types.

## Narrowing in Control Flow

Type checks often appear inside ordinary conditional logic:

```typescript
class Message {
  text: string;

  constructor(text: string) {
    this.text = text;
  }
}

class Image {
  url: string;

  constructor(url: string) {
    this.url = url;
  }
}

function describeContent(content: Message | Image): string {
  if (content instanceof Message) {
    return content.text;
  }
  return content.url;
}
```

This keeps branches explicit and easy to follow.

Another example:

```typescript
class FileResult {
  path: string;

  constructor(path: string) {
    this.path = path;
  }
}

class ErrorResult {
  message: string;

  constructor(message: string) {
    this.message = message;
  }
}

function showResult(result: FileResult | ErrorResult): string {
  if (result instanceof FileResult) {
    return `File: ${result.path}`;
  }
  return `Error: ${result.message}`;
}
```

## Nullable Values

Another common narrowing pattern is checking for `null`:

```typescript
function printName(name: string | null): void {
  if (name !== null) {
    console.info(name.toUpperCase());
  }
}
```

This is often enough for optional state held in properties or function results.

A nullable check also works well with early returns:

```typescript
function titleLength(title: string | null): number {
  if (title === null) {
    return 0;
  }
  return title.length;
}
```

This keeps the non-null branch simple and lets later code treat the value as the narrower type.

## Equality-Based Narrowing

A value can also be narrowed by comparing it to known values:

```typescript
function describeState(state: 'ready' | 'running' | 'done'): string {
  if (state === 'ready') {
    return 'Ready to start';
  }
  if (state === 'running') {
    return 'Currently running';
  }
  return 'Completed';
}
```

Even without explicit class casts, control flow can still narrow the valid possibilities for a value.

This style is often clearer than broad truthy or falsy checks because it names the exact case being handled.

## `typeof` in Expressions

ArkTS allows `typeof` in expression contexts:

```typescript
let count: number = 3;
console.info(typeof count); // number
```

This can be useful for diagnostics, logging, and simple runtime inspection.

You can also use it to distinguish between primitive cases in ordinary control flow:

```typescript
function normalize(value: string | number): string {
  if (typeof value === 'string') {
    return value.trim();
  }
  return value.toString();
}
```

This is especially useful when a union contains primitive types rather than class instances.

## Safe Narrowing Patterns

The safest narrowing patterns in ArkTS are:

- `instanceof` for class-based reference types
- explicit `null` checks
- equality checks for literal cases
- `typeof` in expression contexts
- small, local `as` casts backed by real program logic

For example:

```typescript
function printValue(value: string | number | null): void {
  if (value === null) {
    console.info('No value');
    return;
  }

  if (typeof value === 'string') {
    console.info(value.toUpperCase());
    return;
  }

  console.info(value.toFixed(2));
}
```

This style is explicit, local, and easy to verify.

## Avoiding Unsafe Casts

Casting should not become a shortcut around good type design. If many casts are needed, the API is often too broad or the data model is unclear.

Unsafe style:

```typescript
let unknownValue: Object = 'hello';
let maybeText: string = unknownValue as string;
```

Safer style:

```typescript
function printText(value: string | null): void {
  if (value === null) {
    return;
  }
  console.info(value);
}
```

The safer version avoids a cast entirely by modeling the real states up front.

## ArkTS Restrictions That Affect Casting

ArkTS narrows the TypeScript casting story in several ways:

- only `as T` is supported for cast syntax
- `instanceof` works with reference types, not primitive values
- `typeof` is allowed only in expression contexts, not in type positions
- the `is` operator is not supported; use `instanceof` and `as` instead
- the `in` operator is not supported as a narrowing tool

### Use `as T`, Not Other Cast Syntax

Keep cast syntax simple and explicit:

```typescript
let value: Object = 'guide';
let text: string = value as string;
console.info(text);
```

### Do Not Use `instanceof` on Primitives

This is not an ArkTS-friendly pattern:

```typescript
// let count: number = 42;
// let ok = count instanceof Number;
```

Use plain comparisons and `typeof` for primitive values, and reserve `instanceof` for class instances.

### Do Not Use `typeof` in Type Positions

ArkTS supports `typeof` for runtime expressions, not for writing type queries.

### Do Not Rely on `is` or `in`

If your narrowing strategy depends on `is` or `in`, rewrite it with:

- `instanceof`
- explicit property types
- `null` checks
- clearer class or interface structure

Keep casts and narrowing small, local, and justified by the program's actual control flow.

For control-flow-based narrowing, see `control-flow.md`. For class hierarchies used with `instanceof`, see `inheritance.md`.
