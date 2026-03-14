# Generics

Write reusable code that works with more than one type.

Generics let you express relationships between input and output types without giving up type safety. They are especially useful for utility functions, containers, and wrapper types.

## Generic Functions

Add a type parameter in angle brackets to define a generic function:

```typescript
function firstElement<T>(items: T[]): T | undefined {
  return items[0];
}

let firstName: string | undefined = firstElement<string>(['Alice', 'Bob']);
let firstNumber: number | undefined = firstElement<number>([1, 2, 3]);
```

In many cases the type argument can be inferred from the call site.

## Generic Classes

Classes can also use type parameters:

```typescript
class Box<T> {
  value: T;

  constructor(value: T) {
    this.value = value;
  }
}

let textBox: Box<string> = new Box<string>('hello');
```

## Constraints

Use `extends` to require a type parameter to provide certain members:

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

Constraints make a generic API safer and easier to understand.

## Generic Interfaces

Interfaces can be generic too:

```typescript
interface Repository<T> {
  save(item: T): void;
  load(): T[];
}
```

## ArkTS Notes

ArkTS supports generics, but advanced TypeScript type-level programming is restricted:

- Conditional types are not supported.
- Mapped types are not supported.
- Indexed access types are not supported.
- Type inference for generic function calls can be more limited than in TypeScript.

Prefer straightforward generic APIs with explicit constraints and explicit type arguments when inference becomes unclear.
