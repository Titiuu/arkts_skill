# Control Flow

Control the execution order of a program with conditions, loops, and early exits.

ArkTS provides familiar branch and loop statements, including `if`, `else`, `switch`, `while`, and `for`. These statements help you decide which code runs and how many times it runs.

## Conditional Branches

Use `if` and `else` to execute code conditionally:

```typescript
let temperature: number = 26;

if (temperature > 30) {
  console.info('Hot');
} else if (temperature > 20) {
  console.info('Warm');
} else {
  console.info('Cool');
}
```

The condition must produce a boolean value.

## Switch

Use `switch` when several branches depend on the same value:

```typescript
let level: number = 2;

switch (level) {
  case 1:
    console.info('Beginner');
    break;
  case 2:
    console.info('Intermediate');
    break;
  default:
    console.info('Advanced');
    break;
}
```

`break` ends the current branch. `default` handles unmatched values.

## For Loops

ArkTS supports the classic `for` loop:

```typescript
for (let i = 0; i < 3; i++) {
  console.info(i);
}
```

It also supports `for...of` for iterables such as arrays:

```typescript
let letters: string[] = ['A', 'B', 'C'];

for (let letter of letters) {
  console.info(letter);
}
```

## While Loops

Use `while` when the number of iterations depends on a changing condition:

```typescript
let count: number = 3;

while (count > 0) {
  console.info(count);
  count--;
}
```

## break and continue

Use `break` to leave a loop and `continue` to skip to the next iteration:

```typescript
for (let i = 0; i < 5; i++) {
  if (i === 2) {
    continue;
  }
  if (i === 4) {
    break;
  }
  console.info(i);
}
```

## ArkTS Notes

ArkTS does not support `for...in` for iterating over object contents. When you need array indices, write an index-based loop instead:

```typescript
let values: string[] = ['1.0', '2.0', '3.0'];
for (let i = 0; i < values.length; i++) {
  console.info(values[i]);
}
```

ArkTS also does not support destructuring assignments inside control-flow examples. Read values explicitly from arrays or objects instead of unpacking them.
