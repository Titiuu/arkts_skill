# Interfaces

Describe shared contracts that classes and objects can implement.

An interface defines a named set of members that another type must provide. Interfaces are useful for documenting expected behavior and for sharing a contract across several classes.

## Declaring an Interface

```typescript
interface Named {
  name: string;
}
```

A class can implement the interface by providing all required members:

```typescript
class User implements Named {
  name: string;

  constructor(name: string) {
    this.name = name;
  }
}
```

## Method Requirements

Interfaces can require methods as well as properties:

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

## Extending Interfaces

One interface can extend another:

```typescript
interface NamedEntity {
  id: string;
}

interface PersonLike extends NamedEntity {
  name: string;
}
```

This combines related contracts without repeating members.

## Using Interfaces in APIs

Interfaces work well as parameter and return types:

```typescript
function printName(item: Named): void {
  console.info(item.name);
}
```

## ArkTS Notes

ArkTS interfaces are more restrictive than TypeScript interfaces:

- ArkTS does not support structural typing in the same way as TypeScript. Prefer explicit interface implementation and clear inheritance relationships.
- Indexed signatures are not supported.
- Constructor signatures in interfaces are not supported.
- Interfaces cannot extend classes.

When a design depends on dynamic "shape matching", refactor it into explicit interfaces and classes instead of relying on TypeScript-style structural compatibility.
