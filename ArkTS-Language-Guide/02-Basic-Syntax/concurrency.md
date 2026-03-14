# Concurrency

Coordinate asynchronous work with `Promise`, `async`, and `await`.

Many operations do not finish immediately, such as reading data, sending a request, or waiting for a timer. ArkTS handles this style of work with promises and asynchronous functions.

## Promises

A `Promise<T>` represents a result that will be available later:

```typescript
function loadName(): Promise<string> {
  return Promise.resolve('ArkTS');
}
```

Use `then` to continue when the result arrives:

```typescript
loadName().then((name: string): void => {
  console.info(name);
});
```

## Async Functions

An `async` function returns a promise automatically:

```typescript
async function loadCount(): Promise<number> {
  return 3;
}
```

The return type should still be explicit in documentation and examples.

## Awaiting a Result

Use `await` inside an `async` function to pause until a promise resolves:

```typescript
async function printName(): Promise<void> {
  let name: string = await loadName();
  console.info(name);
}
```

`await` makes asynchronous code read more like synchronous code.

## Handling Asynchronous Errors

Promise rejections can be handled with `try` and `catch` inside an `async` function:

```typescript
async function showResult(): Promise<void> {
  try {
    let count: number = await loadCount();
    console.info(count);
  } catch (error) {
    console.info('Load failed');
  }
}
```

## Running Several Operations

Use `Promise.all` when several independent operations can run together:

```typescript
async function loadSummary(): Promise<void> {
  let results: [string, number] = await Promise.all([
    loadName(),
    loadCount()
  ]);

  console.info(`${results[0]}: ${results[1]}`);
}
```

## ArkTS Notes

This chapter covers only language-level asynchronous programming with `Promise`, `async`, and `await`. For worker threads, task pools, sendable objects, and cross-thread communication, continue with the guides in `../04-Concurrency/`.
