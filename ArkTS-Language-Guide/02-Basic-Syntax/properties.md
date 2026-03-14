# Properties

Store and expose data through typed fields on classes.

In ArkTS documentation, a property usually means a class field that holds instance data. Properties give an object its state and are accessed through dot syntax.

## Stored Properties

A stored property keeps a value as part of an instance:

```typescript
class Rectangle {
  width: number = 0;
  height: number = 0;
}
```

Each instance gets its own property values.

## Reading and Writing Properties

Access a property with dot notation:

```typescript
let box: Rectangle = new Rectangle();
box.width = 10;
box.height = 5;

console.info(box.width * box.height); // 50
```

## Read-Only Properties

Use `readonly` when a property should not change after initialization:

```typescript
class Article {
  readonly id: string;
  title: string;

  constructor(id: string, title: string) {
    this.id = id;
    this.title = title;
  }
}
```

`readonly` helps communicate intent and prevents accidental writes.

## Optional and Nullable Properties

If a property may be absent, model that case explicitly:

```typescript
class Profile {
  nickname: string | null = null;
}
```

This makes the missing-value case visible in the type system.

## ArkTS Notes

ArkTS does not allow code to add or delete properties at runtime. A class definition determines the object layout:

```typescript
class Device {
  name: string = '';
}

let device: Device = new Device();
device.name = 'Phone';
// delete device.name; // Not supported in ArkTS
```

If you need to represent "no value", prefer `null` or another explicit state instead of deleting a property.
