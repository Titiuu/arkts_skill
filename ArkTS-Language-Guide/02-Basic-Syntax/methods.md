# Methods

Add behavior to classes by defining functions inside them.

A method is a function that belongs to a class. Methods usually read or update the properties of an instance through `this`.

## Instance Methods

Define an instance method directly in the class body:

```typescript
class Counter {
  value: number = 0;

  increment(): void {
    this.value += 1;
  }
}
```

Call the method through an instance:

```typescript
let counter: Counter = new Counter();
counter.increment();
console.info(counter.value); // 1
```

## Methods with Parameters and Return Values

Methods use the same typing rules as ordinary functions:

```typescript
class Calculator {
  add(x: number, y: number): number {
    return x + y;
  }
}
```

## Static Methods

Use `static` for methods that belong to the class itself rather than an instance:

```typescript
class Temperature {
  static fromCelsius(celsius: number): number {
    return celsius * 9 / 5 + 32;
  }
}

console.info(Temperature.fromCelsius(25)); // 77
```

## Using `this`

Inside a method, instance members should be accessed through `this`:

```typescript
class Greeter {
  prefix: string = 'Hello';

  greet(name: string): string {
    return `${this.prefix}, ${name}`;
  }
}
```

## ArkTS Notes

ArkTS does not support reassigning object methods at runtime. Define methods in the class body and keep instance behavior stable:

```typescript
class Logger {
  info(text: string): void {
    console.info(text);
  }
}
```

When local helper behavior is needed inside a method, use an arrow function variable instead of a nested function declaration.
