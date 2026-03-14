# Enumerations

Define a fixed set of related values with `enum`.

Enumerations are useful when a value should come from a small, known set of choices. They make code easier to read than using unrelated numbers or strings directly.

## Declaring an Enumeration

Use the `enum` keyword to declare an enumeration:

```typescript
enum Direction {
  Up,
  Down,
  Left,
  Right
}
```

Each member belongs to the enumeration type:

```typescript
let heading: Direction = Direction.Up;
```

## Numeric Enumerations

If you do not assign explicit values, members use sequential numeric values:

```typescript
enum HttpStatus {
  Ok = 200,
  NotFound = 404,
  InternalError = 500
}
```

## String Enumerations

Use string values when the textual form is meaningful:

```typescript
enum Theme {
  Light = 'light',
  Dark = 'dark'
}
```

String enums are often convenient for storage, logging, and UI state.

## Using Enumerations in Control Flow

Enums work well with `switch`:

```typescript
function describeDirection(direction: Direction): string {
  switch (direction) {
    case Direction.Up:
      return 'Move upward';
    case Direction.Down:
      return 'Move downward';
    case Direction.Left:
      return 'Move left';
    case Direction.Right:
      return 'Move right';
    default:
      return 'Unknown';
  }
}
```

## ArkTS Notes

ArkTS keeps enum syntax close to TypeScript, but member initializers are more restricted. Enumeration members can be initialized only with compile-time expressions of the same type:

```typescript
enum Size {
  Small = 1,
  Medium = 2,
  Large = 3
}
```

Keep enum definitions simple and explicit. Do not rely on dynamic expressions or declaration merging.
