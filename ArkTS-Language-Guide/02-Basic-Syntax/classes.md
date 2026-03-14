# Classes

Use classes to define custom reference types with fields and behavior.

Classes package data and operations into a single named type. In ArkTS, classes are an important way to model application state because their layout is explicit and stable.

## Declaring a Class

Use the `class` keyword to define a class:

```typescript
class User {
  name: string = '';
  age: number = 0;
}
```

Create an instance with `new`:

```typescript
let user: User = new User();
user.name = 'Alice';
user.age = 20;
```

## Fields

A field stores data on each instance:

```typescript
class Point {
  x: number = 0;
  y: number = 0;
}
```

Field initializers provide default values and help keep object state valid.

## Visibility

ArkTS supports access modifiers such as `public`, `private`, and `protected`:

```typescript
class Account {
  public id: string = '';
  private balance: number = 0;

  public deposit(amount: number): void {
    this.balance += amount;
  }
}
```

Use `private` and `protected` to control how state is exposed.

## Creating Instances

Constructors initialize new instances:

```typescript
class Person {
  name: string;

  constructor(name: string) {
    this.name = name;
  }
}
```

## ArkTS Notes

ArkTS imposes stricter class rules than TypeScript:

- `#private` identifiers are not supported; use `private`.
- Constructor parameter properties are not supported.
- Object layout cannot be changed at runtime.
- Reassigning object methods is not supported.

For example, fields must be declared in the class body, not inside the constructor parameter list:

```typescript
class Product {
  name: string;
  price: number;

  constructor(name: string, price: number) {
    this.name = name;
    this.price = price;
  }
}
```
