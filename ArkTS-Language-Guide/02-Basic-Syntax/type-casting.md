# Type Casting

Check or convert values when the program needs a more specific type.

ArkTS is statically typed, so type casting should be used carefully and only when the program has enough information to justify a narrower type.

## Using `as`

ArkTS supports `as T` for explicit casts:

```typescript
let value: Object = 'hello';
let text: string = value as string;
```

Use casting only when you know the runtime value is compatible with the target type.

## Type Guards with `instanceof`

`instanceof` lets you check whether a reference value was created from a class:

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

Inside the guarded branch, ArkTS treats the value as the narrower type.

## Nullable Values

A common form of narrowing checks for `null` explicitly:

```typescript
function printName(name: string | null): void {
  if (name !== null) {
    console.info(name.toUpperCase());
  }
}
```

## ArkTS Notes

ArkTS casting rules are stricter than TypeScript in several ways:

- Only `as T` is supported for cast syntax.
- `instanceof` works with reference types, not primitive values.
- `typeof` is allowed in expressions, but not in type positions.
- Casting must not be used to bypass unsupported dynamic patterns such as changing object layout.

For example, this is not valid:

```typescript
let count: number = 42;
// let ok = count instanceof Number; // Not supported in ArkTS
```

Use ordinary value checks for primitives and `instanceof` for class instances.
