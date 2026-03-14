# Advanced Operators

Use arithmetic, comparison, logical, and assignment operators to build expressions.

ArkTS keeps most common operators familiar, but it narrows several JavaScript and TypeScript behaviors to preserve static typing and predictable execution.

## Arithmetic Operators

The standard arithmetic operators work on numeric values:

```typescript
let a: number = 8;
let b: number = 3;

console.info(a + b); // 11
console.info(a - b); // 5
console.info(a * b); // 24
console.info(a / b); // 2.666...
console.info(a % b); // 2
```

## Comparison Operators

Comparison operators produce booleans:

```typescript
let left: number = 10;
let right: number = 20;

console.info(left < right);  // true
console.info(left === right); // false
```

Prefer `===` and `!==` for equality checks.

## Logical Operators

Logical operators combine boolean expressions:

```typescript
let isReady: boolean = true;
let hasPermission: boolean = false;

console.info(isReady && hasPermission); // false
console.info(isReady || hasPermission); // true
console.info(!isReady); // false
```

## Assignment Operators

Compound assignment operators update a variable using its current value:

```typescript
let count: number = 5;
count += 2;
count *= 3;
console.info(count); // 21
```

## Nullish and Optional Operators

Use optional chaining and nullish coalescing when values may be absent:

```typescript
class Profile {
  nickname: string | null = null;
}

let profile: Profile | null = new Profile();
let nickname: string = profile?.nickname ?? 'Guest';
console.info(nickname);
```

## ArkTS Notes

Several TypeScript and JavaScript operator patterns are restricted in ArkTS:

- Unary `+`, `-`, and `~` work only on numeric values.
- `delete` is not supported.
- `in` is not supported.
- The comma operator is supported only in `for` loops.

Use explicit code instead of implicit coercion:

```typescript
let text: string = '5';
let value: number = Number.parseInt(text);
let negative: number = -value;
console.info(negative); // -5
```
