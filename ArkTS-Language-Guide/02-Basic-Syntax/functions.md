# Functions

Group reusable logic into named units with typed parameters and return values.

Functions are one of the core building blocks of ArkTS. A function can accept input, compute a result, and return a value. Because ArkTS emphasizes static typing, parameter and return types should be clear and explicit.

## Defining and Calling Functions

Use the `function` keyword to declare a function:

```typescript
function greet(name: string): string {
  return `Hello, ${name}`;
}

let message: string = greet('ArkTS');
console.info(message);
```

The parameter list and the return type together describe the function signature.

## Parameters

Functions can have multiple parameters:

```typescript
function add(x: number, y: number): number {
  return x + y;
}
```

You can also provide default parameter values:

```typescript
function repeat(text: string, times: number = 2): string {
  let result: string = '';
  for (let i = 0; i < times; i++) {
    result += text;
  }
  return result;
}
```

## Returning Values

Some functions return a value, while others return `void`:

```typescript
function logStatus(status: string): void {
  console.info(status);
}
```

When a function returns a value that other code depends on, an explicit return type improves readability and avoids inference limits in ArkTS.

## Function Types

Functions are values and can be assigned to variables:

```typescript
let operation: (a: number, b: number) => number = add;
console.info(operation(3, 4)); // 7
```

Function type syntax is useful when a variable, parameter, or property stores a callable value.

## Arrow Functions

Use arrow functions for short inline logic:

```typescript
let square: (value: number) => number = (value: number): number => {
  return value * value;
};
```

Arrow functions are also the preferred replacement when you need local callable behavior inside another function.

## ArkTS Notes

ArkTS restricts several TypeScript patterns related to functions:

- Nested function declarations are not supported. Use an arrow function stored in a local variable.
- Destructuring parameters are not supported. Pass arguments explicitly and read fields inside the function body.
- `any` and `unknown` are not supported, so callable APIs should use concrete types or generics.
- Functions should not rely on `call`, `apply`, or `bind`.

For example, use a lambda instead of a nested function:

```typescript
function printTotal(a: number, b: number): void {
  let printLine: (text: string) => void = (text: string): void => {
    console.info(text);
  };

  let total: number = a + b;
  printLine(`Total: ${total}`);
}
```
