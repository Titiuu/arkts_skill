# Inheritance

Create a new class from an existing class by using `extends`.

Inheritance allows one class to build on another class. A derived class receives the accessible properties and methods of the base class, can introduce new members of its own, and can replace behavior by overriding methods. This is useful when several classes share a meaningful common model and should expose a compatible API.

In ArkTS, inheritance should be intentional rather than convenient. It is not a general substitute for "these two classes happen to look similar". Because ArkTS does not rely on structural typing, a class hierarchy should represent a real conceptual relationship.

## Defining a Base Class

Start with a class that describes shared state or shared behavior:

```typescript
class Animal {
  name: string;

  constructor(name: string) {
    this.name = name;
  }

  speak(): string {
    return `${this.name} makes a sound`;
  }
}
```

This class now acts as a common parent for more specific animal types.

A base class should capture behavior that is genuinely shared. If the base type is too vague or too broad, derived classes quickly become confusing.

## Creating a Derived Class

Use `extends` to derive from a base class:

```typescript
class Dog extends Animal {
  speak(): string {
    return `${this.name} barks`;
  }
}
```

The derived class inherits `name` and replaces `speak()` with a more specific implementation.

A derived class may also inherit methods and fields without redefining them:

```typescript
let dog: Dog = new Dog('Buddy');
console.info(dog.name);
console.info(dog.speak());
```

## Calling `super`

If a derived class defines a constructor, it must call `super(...)` before using `this`:

```typescript
class GuideDog extends Dog {
  role: string;

  constructor(name: string, role: string) {
    super(name);
    this.role = role;
  }
}
```

The `super(...)` call initializes the base-class part of the object. After that, the derived class can finish its own initialization.

### Why `super` Comes First

The base class owns part of the object state. Its constructor must run before the derived class can safely rely on inherited members:

```typescript
class Vehicle {
  label: string;

  constructor(label: string) {
    this.label = label;
  }
}

class Car extends Vehicle {
  wheels: number;

  constructor(label: string, wheels: number) {
    super(label);
    this.wheels = wheels;
  }
}
```

This ordering keeps initialization rules explicit and predictable.

## Adding New Members

A derived class can add new properties and methods:

```typescript
class Bird extends Animal {
  canFly: boolean;

  constructor(name: string, canFly: boolean) {
    super(name);
    this.canFly = canFly;
  }

  flyDescription(): string {
    if (this.canFly) {
      return `${this.name} can fly`;
    }
    return `${this.name} cannot fly`;
  }
}
```

Inheritance is most useful when the derived class truly is a specialized version of the base class.

The base class provides the common vocabulary; the subclass adds details that only it needs.

## Overriding Methods

A derived class may replace inherited behavior:

```typescript
class Cat extends Animal {
  speak(): string {
    return `${this.name} meows`;
  }
}
```

When overriding a method, preserve the basic meaning of the base-class API so the class hierarchy remains understandable.

For example, if `speak()` is meant to return a human-readable sound description, each subclass should continue doing that rather than changing the method into something unrelated.

### Reusing Base Behavior with `super`

An override can also build on the base implementation:

```typescript
class LoudDog extends Dog {
  speak(): string {
    return super.speak().toUpperCase();
  }
}
```

Use this when the derived behavior is a refinement of the base behavior rather than a total replacement.

## Inherited State and Behavior

A subclass automatically inherits accessible members from the base class:

```typescript
class Employee {
  name: string;

  constructor(name: string) {
    this.name = name;
  }

  describe(): string {
    return `Employee: ${this.name}`;
  }
}

class Manager extends Employee {
  teamSize: number;

  constructor(name: string, teamSize: number) {
    super(name);
    this.teamSize = teamSize;
  }
}

let manager: Manager = new Manager('Grace', 5);
console.info(manager.describe());
```

The subclass can use inherited members directly as long as their visibility allows it.

## Protected Members

Use `protected` when a base class wants to share internal implementation details with subclasses:

```typescript
class Vehicle {
  protected speed: number = 0;

  protected accelerate(step: number): void {
    this.speed += step;
  }
}

class Car extends Vehicle {
  increaseSpeed(): void {
    this.accelerate(10);
  }
}
```

Outside code cannot access `protected` members directly. They are intended for the hierarchy itself, not for general callers.

### When to Choose `protected`

Use `protected` only when subclasses genuinely need access to the member. If outside code should not see it and subclasses do not need it either, keep it `private`.

## When Inheritance Helps

Inheritance is a good fit when:

- several classes share common state or behavior
- the relationship is truly "is a kind of"
- the base class defines a meaningful common API
- subclasses should be usable anywhere the base class is expected

Examples that often make sense:

- `Dog` extends `Animal`
- `Manager` extends `Employee`
- `CachedFileResource` extends `FileResource`

Do not use inheritance only to avoid writing duplicate lines if the types are not conceptually related.

## When Inheritance Hurts

Inheritance is usually a poor fit when:

- the relationship is really "has a" rather than "is a"
- the base class exists only to share a few utility methods
- subclasses need to ignore or fight the base behavior
- the hierarchy becomes deep and hard to follow

For example, if a `ReportPrinter` needs a `Logger`, that is usually composition, not inheritance. The class should contain a logger field instead of extending `Logger`.

## Inheritance and Interfaces

Classes inherit from classes, while interfaces define contracts:

```typescript
interface Printable {
  print(): string;
}

class Report implements Printable {
  title: string;

  constructor(title: string) {
    this.title = title;
  }

  print(): string {
    return this.title;
  }
}
```

Use class inheritance for shared implementation and shared stored state. Use interfaces for shared requirements.

### Combining Both

A class can both extend a class and implement interfaces:

```typescript
interface Named {
  displayName(): string;
}

class Person {
  name: string;

  constructor(name: string) {
    this.name = name;
  }
}

class EmployeeRecord extends Person implements Named {
  displayName(): string {
    return this.name;
  }
}
```

This is often a good way to separate shared implementation from shared API promises.

## Designing Base Classes Carefully

A base class should:

- have a clear responsibility
- expose behavior that is meaningful for all subclasses
- avoid forcing unrelated state onto subclasses
- remain small enough to understand easily

If every subclass overrides most of the base class, the base class may not be a good abstraction.

## ArkTS Restrictions That Affect Inheritance

ArkTS requires inheritance relationships to be explicit:

- structural typing should not be relied on as a substitute for inheritance
- classes can implement interfaces, not classes
- interfaces cannot extend classes
- prototype-based inheritance tricks are not supported
- `new.target` is not supported

### Do Not Rely on Structural Similarity

Two classes with the same public shape are still different types unless they are explicitly related:

```typescript
class AdminUser {
  name: string = '';

  greet(): string {
    return `Hello, ${this.name}`;
  }
}

class GuestUser {
  name: string = '';

  greet(): string {
    return `Welcome, ${this.name}`;
  }
}
```

These classes may look similar, but ArkTS does not treat them as interchangeable just because their public members happen to line up.

If shared meaning exists, introduce a common base class or an interface deliberately.

### Use `implements` Only with Interfaces

Do not try to use `implements` with another class. Shared implementation belongs in a base class through `extends`; shared requirements belong in interfaces through `implements`.

### Do Not Use Prototype Tricks

Avoid JavaScript-style prototype reassignment or runtime inheritance manipulation:

```typescript
// Avoid patterns such as:
// Derived.prototype = Object.create(Base.prototype);
```

ArkTS expects inheritance to be declared statically in the class definition.

These restrictions keep type relationships visible in the source code instead of hiding them in runtime behavior.

For constructor rules in class hierarchies, see `initialization.md`. For interface-based contracts, see `interfaces.md`.
