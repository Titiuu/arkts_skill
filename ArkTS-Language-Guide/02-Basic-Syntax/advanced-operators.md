# Advanced Operators

Use operators to build expressions that compute, compare, combine, and update values.

Operators are part of everyday ArkTS code: arithmetic, comparison, logical conditions, nullish handling, and property access all depend on them. ArkTS keeps many familiar JavaScript operators, but it intentionally narrows several behaviors so that the code remains statically typed and predictable.

This chapter focuses on the operators that show up frequently in real ArkTS code and on the rules that make their behavior easier to reason about.

## Arithmetic Operators

Arithmetic operators work on numeric values:

```typescript
let a: number = 8;
let b: number = 3;

console.info(a + b); // 11
console.info(a - b); // 5
console.info(a * b); // 24
console.info(a / b); // 2.666...
console.info(a % b); // 2
```

Use these operators for ordinary numeric calculations.

Arithmetic expressions are often easier to read when intermediate meaning is visible:

```typescript
let width: number = 4;
let height: number = 6;
let area: number = width * height;
console.info(area); // 24
```

## Unary Numeric Operators

Unary `+`, `-`, and `~` apply to numeric values:

```typescript
let value: number = 5;
console.info(+value); // 5
console.info(-value); // -5
console.info(~value); // -6
```

In ArkTS, these operators are intentionally restricted. They do not perform JavaScript-style string coercion.

That means code such as this should be avoided:

```typescript
// let text: string = '5';
// let result = +text;
```

Use explicit conversion instead:

```typescript
let text: string = '5';
let result: number = Number.parseInt(text, 10);
console.info(result);
```

## Assignment Operators

Assignment stores a value in a variable:

```typescript
let count: number = 1;
count = 2;
```

Compound assignment combines an operation with reassignment:

```typescript
let total: number = 10;
total += 5;
total *= 2;
console.info(total); // 30
```

These operators help keep update logic short and readable.

Common compound assignments include:

- `+=`
- `-=`
- `*=`
- `/=`
- `%=` 

Use them when the updated value is conceptually "the old value, adjusted".

## Comparison Operators

Comparison operators produce boolean values:

```typescript
let left: number = 10;
let right: number = 20;

console.info(left < right);   // true
console.info(left <= right);  // true
console.info(left > right);   // false
console.info(left >= right);  // false
console.info(left === right); // false
console.info(left !== right); // true
```

Prefer `===` and `!==` in examples and production code. They communicate exact comparison more clearly than looser JavaScript equality rules.

Comparison operators are commonly used in:

- validation logic
- loop conditions
- sorting and ranking logic
- state transitions

## Logical Operators

Logical operators combine boolean expressions:

```typescript
let isReady: boolean = true;
let hasPermission: boolean = false;

console.info(isReady && hasPermission); // false
console.info(isReady || hasPermission); // true
console.info(!isReady);                 // false
```

Logical operators are often used in conditions and guard-style checks.

### Short-Circuit Evaluation

Logical expressions are evaluated from left to right and may stop early:

```typescript
let enabled: boolean = false;

if (enabled && 10 / 2 > 1) {
  console.info('reachable only when enabled is true');
}
```

Short-circuit behavior is useful, but expressions should still stay readable. Avoid hiding too much control flow inside one dense boolean expression.

## Conditional Operator

The conditional operator chooses one of two values:

```typescript
let score: number = 85;
let result: string = score >= 60 ? 'pass' : 'fail';
console.info(result);
```

It is useful for short value-producing branches. For longer logic, use `if` statements instead.

Good use:

```typescript
let label: string = score >= 90 ? 'excellent' : 'standard';
```

Poor use:

- long nested conditions
- multi-step side effects
- complex branching that hides intent

## String Concatenation and Interpolation

The `+` operator can concatenate strings:

```typescript
let first: string = 'Ark';
let second: string = 'TS';
let full: string = first + second;
console.info(full); // ArkTS
```

Template literals are often easier to read when values of different types are involved:

```typescript
let count: number = 3;
console.info(`Count: ${count}`);
```

Use string concatenation for very small joins, and prefer interpolation when the result is a larger sentence or mixed-type output.

## Nullish Coalescing

Use `??` to provide a default only when the left side is `null` or `undefined`:

```typescript
let nickname: string | null = null;
let visibleName: string = nickname ?? 'Guest';
console.info(visibleName);
```

This is especially useful when the missing-value case is valid and explicit.

`??` differs from broad truthy logic because it does not replace meaningful values like `''` or `0`.

```typescript
let customLabel: string = '';
let label: string = customLabel ?? 'Default';
console.info(label); // ''
```

## Optional Chaining

Optional chaining safely accesses a property when the receiver may be absent:

```typescript
class Profile {
  nickname: string | null = null;
}

let profile: Profile | null = new Profile();
let nicknameLength: number | undefined = profile?.nickname?.length;
console.info(nicknameLength);
```

This avoids repeated null checks for simple access chains.

Use optional chaining for:

- nullable object references
- short access sequences
- derived reads where missing data should simply stop the chain

If the logic becomes more important than the access itself, explicit `if` checks are usually clearer.

## Operator Precedence

Some expressions need parentheses for clarity:

```typescript
let result: number = (2 + 3) * 4;
console.info(result); // 20
```

Even when the precedence rules are known, parentheses often make examples easier to read.

Prefer clarity over cleverness:

```typescript
let valid: boolean = (score > 60 && attempts < 3) || isAdmin;
```

The extra grouping helps the reader see the intended logic immediately.

## Property and Element Access

Dot syntax accesses named properties:

```typescript
class Point {
  x: number = 1;
  y: number = 2;
}

let point: Point = new Point();
console.info(point.x);
```

Bracket syntax accesses array elements:

```typescript
let values: number[] = [10, 20, 30];
console.info(values[1]); // 20
```

In ArkTS, bracket access should follow declared types rather than dynamic object patterns.

## Expression Clarity Guidelines

Operators are compact, but compact code is not always clear code.

Prefer:

- one meaningful expression over several tiny temporary steps when the result stays readable
- parentheses when precedence may be misread
- explicit conversion instead of implicit coercion
- named variables when an expression becomes dense

For example:

```typescript
let subtotal: number = 80;
let tax: number = 8;
let total: number = subtotal + tax;
```

This is often easier to understand than one oversized expression with several unrelated operations.

## ArkTS Restrictions That Affect Operators

Several JavaScript and TypeScript operators or usages are restricted in ArkTS:

- unary `+`, `-`, and `~` work only on numeric values
- `delete` is not supported
- `in` is not supported
- the comma operator is supported only in `for` loops
- `typeof` is allowed in expressions, not in type positions

### Do Not Use `delete`

ArkTS objects have an explicit, stable layout, so deleting properties is not part of the language model:

```typescript
class Device {
  name: string = 'Phone';
}
```

Do not teach patterns like:

```typescript
// let device: Device = new Device();
// delete device.name;
```

If a field may be absent, model that with `null`, a default value, or a different data structure.

### Do Not Use `in`

The `in` operator is not supported in ArkTS. Do not use it to probe object layout dynamically.

Prefer:

- declared properties
- `instanceof` for class hierarchies
- explicit collection APIs such as `Map.has()`

### Use the Comma Operator Only Where ArkTS Allows It

The comma operator is supported only in `for` loop headers. Avoid it elsewhere because it reduces readability and falls outside ArkTS's supported expression style.

### Prefer Explicit Conversion

Instead of implicit coercion:

```typescript
let text: string = '5';
let value: number = Number.parseInt(text, 10);
let negative: number = -value;
console.info(negative); // -5
```

Instead of deleting a property or probing dynamic object layout, represent the missing state explicitly with `null`, a default value, or a more suitable container such as `Map`.

These restrictions are not arbitrary. They keep ArkTS expressions explicit, statically meaningful, and easier to maintain.

For operators used in conditions and loops, see `control-flow.md`. For casts and narrowing related to `instanceof` and `typeof`, see `type-casting.md`.
