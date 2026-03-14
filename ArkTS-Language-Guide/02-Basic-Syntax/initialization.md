# Initialization

Prepare a new instance by giving its properties valid initial values.

Initialization in ArkTS happens through constructors and field initializers. A class instance should leave initialization in a usable and type-safe state.

## Default Field Values

Field initializers are the simplest way to provide starting values:

```typescript
class Settings {
  theme: string = 'light';
  fontSize: number = 14;
}
```

If a default value is appropriate, this is often the clearest option.

## Constructors

Use a constructor when values must come from the caller:

```typescript
class Book {
  title: string;
  pageCount: number;

  constructor(title: string, pageCount: number) {
    this.title = title;
    this.pageCount = pageCount;
  }
}
```

## Combining Defaults and Parameters

You can mix field defaults with constructor assignments:

```typescript
class Connection {
  host: string;
  port: number = 8080;

  constructor(host: string) {
    this.host = host;
  }
}
```

## Initialization in Derived Classes

Derived classes must initialize the base part of the object with `super(...)`:

```typescript
class Employee {
  name: string;

  constructor(name: string) {
    this.name = name;
  }
}

class Manager extends Employee {
  teamSize: number;

  constructor(name: string, teamSize: number) {
    super(name);
    this.teamSize = teamSize;
  }
}
```

## ArkTS Notes

ArkTS does not support declaring fields directly in the constructor parameter list. Declare the fields in the class body first, then assign them in the constructor:

```typescript
class Order {
  id: string;
  total: number;

  constructor(id: string, total: number) {
    this.id = id;
    this.total = total;
  }
}
```

This keeps object layout explicit and consistent with ArkTS class rules.
