# Inheritance

Build a new class from an existing class by using `extends`.

Inheritance lets one class reuse fields and methods from another class. A derived class can add new members or override inherited behavior.

## Defining a Base Class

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

## Creating a Derived Class

Use `extends` to derive a new class:

```typescript
class Dog extends Animal {
  speak(): string {
    return `${this.name} barks`;
  }
}
```

## Calling `super`

A derived class constructor must call `super(...)` before using `this`:

```typescript
class GuideDog extends Dog {
  role: string;

  constructor(name: string, role: string) {
    super(name);
    this.role = role;
  }
}
```

## Protected Members

Use `protected` when a member should be available to subclasses but not to outside code:

```typescript
class Vehicle {
  protected speed: number = 0;

  protected accelerate(step: number): void {
    this.speed += step;
  }
}
```

## ArkTS Notes

ArkTS does not support intersection types as a substitute for inheritance. When a type should combine behavior from several parents, prefer interface inheritance or an explicit class hierarchy.

ArkTS also does not support structural typing, so inheritance relationships should be intentional and explicit instead of relying on matching member shapes.
