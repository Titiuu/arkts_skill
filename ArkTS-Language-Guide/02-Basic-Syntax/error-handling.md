# Error Handling

Respond to failures with `try`, `catch`, `finally`, and typed error objects.

Programs can fail because input is invalid, a resource is missing, or an operation cannot be completed. ArkTS handles such cases with exceptions represented by `Error` objects.

## Throwing Errors

Use `throw` to stop normal execution and report a failure:

```typescript
function divide(a: number, b: number): number {
  if (b === 0) {
    throw new Error('Division by zero');
  }
  return a / b;
}
```

## Catching Errors

Wrap a risky operation in `try` and handle failures in `catch`:

```typescript
try {
  console.info(divide(10, 0));
} catch (error) {
  console.info('Operation failed');
}
```

The `catch` block runs only when an exception is thrown.

## finally

Use `finally` for cleanup that must happen whether the operation succeeds or fails:

```typescript
function readConfig(): void {
  console.info('Open resource');
  try {
    console.info('Read config');
  } finally {
    console.info('Close resource');
  }
}
```

## Custom Error Types

Create a derived error class when you need more specific failure information:

```typescript
class ValidationError extends Error {
  constructor(message: string) {
    super(message);
  }
}
```

## ArkTS Notes

ArkTS restricts error handling more tightly than JavaScript and TypeScript:

- `throw` must use `Error` or a class derived from `Error`.
- Do not annotate the `catch` variable type.
- Prefer explicit, typed error classes for predictable handling.

This is valid ArkTS:

```typescript
function requireName(name: string | null): string {
  if (name === null) {
    throw new ValidationError('Name is required');
  }
  return name;
}
```
