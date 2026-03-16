# Methods

Attach behavior to a class with functions defined inside the class body.

A method is a function that belongs to a class. Methods typically read or update properties, enforce invariants, and give an object behavior that matches its role in the program. If properties describe what an object *has*, methods describe what an object *can do*.

In ArkTS, methods are also part of a class's explicit structure. They should be defined in the class body, called through the instance or type, and used to keep state-related logic close to the data it affects. This makes object behavior easier to discover and harder to misuse.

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

Call the method on an instance:

```typescript
let counter: Counter = new Counter();
counter.increment();
console.info(counter.value); // 1
```

Instance methods operate on the state of a specific object. That is why they are called on an instance rather than on the class itself.

## Methods with Parameters

Methods accept parameters just like ordinary functions:

```typescript
class Calculator {
  add(x: number, y: number): number {
    return x + y;
  }
}
```

Parameter types should be clear, especially when the method is part of the public API of the class.

Methods often become easier to understand when parameters describe intent rather than mechanics:

```typescript
class Timer {
  setDuration(seconds: number): void {
    console.info(`Duration set to ${seconds}`);
  }
}
```

## Methods That Return Values

Many methods compute and return a result:

```typescript
class Rectangle {
  width: number;
  height: number;

  constructor(width: number, height: number) {
    this.width = width;
    this.height = height;
  }

  area(): number {
    return this.width * this.height;
  }
}
```

Methods that return values often answer questions about the current object:

- `area()` computes a measurement
- `isActive()` reports state
- `currentBalance()` exposes a safe view of internal data

Explicit return types improve readability in guide examples and help keep method contracts stable.

## Using `this`

Inside an instance method, use `this` to refer to the current object:

```typescript
class Greeter {
  prefix: string = 'Hello';

  greet(name: string): string {
    return `${this.prefix}, ${name}`;
  }
}
```

Without `this`, the code could refer to a different name in the surrounding scope if one exists.

### Why `this` Matters

Methods usually need access to the object's own properties:

```typescript
class Light {
  enabled: boolean = false;

  turnOn(): void {
    this.enabled = true;
  }

  turnOff(): void {
    this.enabled = false;
  }
}
```

Here, `this.enabled` clearly means "the `enabled` field on the current `Light` instance".

### Disambiguating Parameter Names

`this` is also useful when a parameter name and a property name are the same:

```typescript
class User {
  name: string = '';

  rename(name: string): void {
    this.name = name;
  }
}
```

The left side refers to the property, and the right side refers to the parameter.

## Updating Object State

Methods often exist to enforce safe updates to properties:

```typescript
class BankAccount {
  private balance: number = 0;

  deposit(amount: number): void {
    if (amount > 0) {
      this.balance += amount;
    }
  }

  currentBalance(): number {
    return this.balance;
  }
}
```

This pattern keeps validation inside the class instead of scattering it across unrelated code.

### Methods as the Safe Way to Change State

When direct writes could break invariants, a method is usually the better API:

```typescript
class ProgressTracker {
  private progress: number = 0;

  updateProgress(value: number): void {
    if (value < 0) {
      this.progress = 0;
      return;
    }
    if (value > 100) {
      this.progress = 100;
      return;
    }
    this.progress = value;
  }

  currentProgress(): number {
    return this.progress;
  }
}
```

The method protects the object from invalid state.

## Methods Calling Other Methods

Methods often collaborate inside the same class:

```typescript
class Order {
  subtotal: number;

  constructor(subtotal: number) {
    this.subtotal = subtotal;
  }

  tax(): number {
    return this.subtotal * 0.1;
  }

  total(): number {
    return this.subtotal + this.tax();
  }
}
```

This keeps related logic grouped together and avoids repeating calculations in multiple places.

## Static Methods

Static methods belong to the class rather than to an instance:

```typescript
class Temperature {
  static fromCelsius(celsius: number): number {
    return celsius * 9 / 5 + 32;
  }
}

console.info(Temperature.fromCelsius(25)); // 77
```

Use a static method when the behavior conceptually belongs to the type as a whole instead of one particular instance.

Static methods are useful for:

- conversion helpers
- named factory-style creation
- utility operations tied to a type

```typescript
class IdGenerator {
  static next(prefix: string, value: number): string {
    return `${prefix}-${value}`;
  }
}
```

Call a static method on the class itself, not on an object instance.

## Methods and Callbacks

Methods can call other functions or accept callback parameters:

```typescript
class Processor {
  apply(values: number[], transform: (value: number) => number): number[] {
    let result: number[] = [];
    for (let value of values) {
      result.push(transform(value));
    }
    return result;
  }
}
```

This is a common way to combine object-oriented structure with functional-style helpers.

Callbacks passed into methods should usually be simple and explicitly typed. That keeps the boundary between the object and external logic easy to follow.

## Local Helper Logic Inside Methods

When a method needs a small helper, use an arrow function variable:

```typescript
class Reporter {
  printTwice(text: string): void {
    let printLine: (value: string) => void = (value: string): void => {
      console.info(value);
    };

    printLine(text);
    printLine(text);
  }
}
```

This works well with ArkTS restrictions on nested function declarations.

Use this pattern for short, local-only helpers. If the helper becomes reusable or important to the public behavior of the class, promote it to a named method.

## Read-Only and Query-Style Methods

Not every method changes state. Some methods simply expose derived information:

```typescript
class Circle {
  radius: number;

  constructor(radius: number) {
    this.radius = radius;
  }

  diameter(): number {
    return this.radius * 2;
  }
}
```

These query-style methods are useful when:

- the value is derived from other fields
- computing it on demand is clearer than storing it
- you want a named operation rather than direct arithmetic at each call site

## Method Design Guidelines

Prefer methods that are:

- centered on one responsibility
- clearly named after an action or query
- small enough to understand quickly
- close to the state they read or modify
- explicit about parameter and return types

Good method names usually sound like verbs or questions:

- `deposit`
- `reset`
- `rename`
- `isReady`
- `currentBalance`

If a method starts handling several unrelated concerns, split it before the class becomes hard to reason about.

## ArkTS Restrictions That Affect Methods

ArkTS keeps methods more static than JavaScript:

- reassigning object methods at runtime is not supported
- nested function declarations inside methods are not supported
- using `this` inside stand-alone functions is not supported
- `Function.call` and `Function.apply` are not supported
- `Function.bind` is not supported

### Define Behavior in the Class Body

Declare methods directly in the class:

```typescript
class Logger {
  info(text: string): void {
    console.info(text);
  }
}
```

Do not patch methods in later:

```typescript
// Avoid JavaScript-style patterns such as:
// logger.info = otherFunction;
```

### Do Not Rely on Function-Style `this`

ArkTS expects `this` to be used in conventional class methods, not in detached stand-alone functions:

```typescript
class Clock {
  ticks: number = 0;

  tick(): void {
    this.ticks++;
  }
}
```

This is better than passing methods around and trying to recover `this` with `bind()`, `call()`, or `apply()`.

### Use Arrow Functions for Local Logic

If a method needs local helper behavior, prefer a typed arrow function:

```typescript
class Formatter {
  print(value: string): void {
    let write: (text: string) => void = (text: string): void => {
      console.info(text);
    };

    write(value.trim());
  }
}
```

This preserves a stable class shape and keeps behavior visible where the class is declared.

For class declarations, see `classes.md`. For access modifiers on members, see `properties.md`. For inherited methods, see `inheritance.md`.
