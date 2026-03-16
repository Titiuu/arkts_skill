# Generics

Write reusable code that works across several types without losing type safety.

Generics allow a function, class, or interface to express a relationship between types instead of hard-coding one specific type. They are one of the most useful tools for building reusable ArkTS APIs, especially for containers, lookup utilities, and transformation functions.

The key idea is simple: instead of saying "this works only for strings" or "this works only for numbers", generic code says "this works for any type, and I will preserve the relationship between the input type and the output type". That gives you reuse without throwing away type information.

## Why Generics Matter

Without generics, the same logic often has to be repeated for different types:

```typescript
function firstString(items: string[]): string | undefined {
  return items[0];
}

function firstNumber(items: number[]): number | undefined {
  return items[0];
}
```

These functions are structurally the same. Generics let one definition cover both cases:

```typescript
function firstElement<T>(items: T[]): T | undefined {
  return items[0];
}
```

This is the core reason generics exist: one algorithm can stay reusable while the type remains precise.

## Generic Functions

Add a type parameter in angle brackets:

```typescript
function firstElement<T>(items: T[]): T | undefined {
  return items[0];
}

let firstName: string | undefined = firstElement<string>(['Ada', 'Grace']);
let firstValue: number | undefined = firstElement<number>([10, 20]);
```

The type parameter `T` connects the input type and the output type. If the input array holds `string`, the result is `string | undefined`; if it holds `number`, the result is `number | undefined`.

Good generic functions usually make one or more type relationships visible:

- input element type to output element type
- callback input type to callback result type
- stored value type to retrieved value type

## Type Argument Inference

ArkTS can often infer the type argument from the call:

```typescript
let nameResult: string | undefined = firstElement(['A', 'B']);
let numberResult: number | undefined = firstElement([1, 2, 3]);
```

Inference is convenient, but explicit type arguments can improve readability when a call site is complex:

```typescript
let explicitResult: string | undefined = firstElement<string>(['x', 'y']);
```

Use explicit type arguments when:

- inference is unclear to the reader
- the call involves several generic parameters
- you want to make the intended type obvious in documentation examples

## Generic Functions with Several Type Parameters

Some reusable functions relate more than one type:

```typescript
function mapValues<Input, Output>(
  items: Input[],
  transform: (value: Input) => Output
): Output[] {
  let result: Output[] = [];
  for (let item of items) {
    result.push(transform(item));
  }
  return result;
}

let lengths: number[] = mapValues<string, number>(
  ['ArkTS', 'Guide'],
  (value: string): number => {
    return value.length;
  }
);
```

This pattern appears frequently in collection processing.

Here, the generic parameters express two different roles:

- `Input` is the original item type
- `Output` is the transformed item type

## Generic Classes

Classes can also be generic:

```typescript
class Box<T> {
  value: T;

  constructor(value: T) {
    this.value = value;
  }
}

let textBox: Box<string> = new Box<string>('hello');
let countBox: Box<number> = new Box<number>(3);
```

The same class definition can now store different kinds of values while remaining type-safe.

Generic classes are useful for:

- wrappers
- containers
- caches
- reusable state holders

Another example:

```typescript
class Pair<T> {
  first: T;
  second: T;

  constructor(first: T, second: T) {
    this.first = first;
    this.second = second;
  }
}
```

## Generic Interfaces

Interfaces can declare type parameters too:

```typescript
interface Repository<T> {
  save(item: T): void;
  load(): T[];
}
```

This is useful for service layers, data adapters, and typed infrastructure code.

Generic interfaces work especially well when several implementations should follow the same type relationship:

```typescript
interface Converter<Input, Output> {
  convert(value: Input): Output;
}
```

## Constraints

Use `extends` to limit the kinds of types a generic parameter can accept:

```typescript
interface HasLength {
  length: number;
}

function longer<T extends HasLength>(a: T, b: T): T {
  if (a.length >= b.length) {
    return a;
  }
  return b;
}
```

Constraints let the generic code rely on a known capability such as `.length`.

Without the constraint, the function would not be allowed to access `length` because not every type has that property.

### Why Constraints Help

Constraints are useful when the algorithm needs a specific capability but should still work across multiple concrete types:

```typescript
function printLength<T extends HasLength>(value: T): void {
  console.info(value.length);
}
```

This works for strings, arrays, and other values that expose `length`.

## Generic APIs and Collections

Generics are especially natural with collection types:

```typescript
function takeFirstTwo<T>(items: T[]): T[] {
  let result: T[] = [];
  for (let i = 0; i < items.length && i < 2; i++) {
    result.push(items[i]);
  }
  return result;
}
```

This function works for `string[]`, `number[]`, and arrays of user-defined classes alike.

Another common pattern is generic search:

```typescript
function containsValue<T>(items: T[], target: T): boolean {
  for (let item of items) {
    if (item === target) {
      return true;
    }
  }
  return false;
}
```

Generics are often the simplest way to write reusable array and map helpers without repeating the same logic for every element type.

## Practical Generic Patterns

### Generic Wrapper

```typescript
class Result<T> {
  value: T;

  constructor(value: T) {
    this.value = value;
  }
}
```

### Generic Mapping Helper

```typescript
function toStrings<T>(items: T[]): string[] {
  let result: string[] = [];
  for (let item of items) {
    result.push(item.toString());
  }
  return result;
}
```

### Generic Repository Contract

```typescript
interface Store<T> {
  add(item: T): void;
  all(): T[];
}
```

These are practical examples of where generics improve reuse without making the code harder to read.

## Guidelines for Writing Good Generic Code

Generic code is most useful when:

- the same logic genuinely applies to several types
- the type parameter appears in more than one meaningful position
- constraints are added only when the logic needs them
- the generic relationship is easy to explain

If a function works for only one concrete type, a non-generic definition is usually clearer.

Also prefer:

- fewer type parameters over many unnecessary ones
- meaningful generic names like `Input` and `Output` when they improve clarity
- straightforward signatures over clever type tricks

## ArkTS Restrictions That Affect Generics

ArkTS supports practical generics, but it does not support the full TypeScript type-manipulation toolbox:

- conditional types are not supported
- mapped types are not supported
- indexed access types are not supported
- some generic inference cases are more limited than in TypeScript
- only a subset of TypeScript utility types is supported

That means ArkTS generics should focus on:

- reusable functions
- reusable classes
- reusable interfaces
- simple constraints

### Prefer Value-Level Reuse Over Type-Level Tricks

For ArkTS documentation and production code, prefer straightforward generics over advanced type-level programming. A readable generic function or generic class is usually better than a clever but hard-to-maintain type construction.

This is the style to aim for:

```typescript
function lastElement<T>(items: T[]): T | undefined {
  if (items.length === 0) {
    return undefined;
  }
  return items[items.length - 1];
}
```

Keep generic APIs practical and easy to explain.

For generic contracts, see `interfaces.md`. For generic arrays and maps used in everyday code, see `collection-types.md`.
