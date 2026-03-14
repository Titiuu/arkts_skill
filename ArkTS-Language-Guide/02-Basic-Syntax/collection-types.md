# Collection Types

Store groups of values by using arrays, sets, and maps.

ArkTS collections are statically typed. Each collection declares the element type it stores, which makes insertion and retrieval predictable at compile time.

## Arrays

An array stores an ordered list of values of the same type:

```typescript
let scores: number[] = [95, 88, 76];
console.info(scores[0]); // 95
```

Create an empty array by writing the element type explicitly:

```typescript
let names: string[] = [];
names.push('Alice');
names.push('Bob');
```

Common array operations include `push`, `pop`, `length`, and indexed access.

## Iterating Over Arrays

Use `for...of` when you need each element:

```typescript
let fruits: string[] = ['apple', 'banana', 'orange'];

for (let fruit of fruits) {
  console.info(fruit);
}
```

Use an index-based `for` loop when you need the element position:

```typescript
for (let i = 0; i < fruits.length; i++) {
  console.info(`${i}: ${fruits[i]}`);
}
```

## Sets

A `Set<T>` stores unique values:

```typescript
let tags: Set<string> = new Set<string>();
tags.add('arkts');
tags.add('guide');
tags.add('arkts');

console.info(tags.size); // 2
```

Use a set when you care about membership and uniqueness more than ordering.

## Maps

A `Map<K, V>` stores key-value pairs:

```typescript
let capitals: Map<string, string> = new Map<string, string>();
capitals.set('China', 'Beijing');
capitals.set('France', 'Paris');

console.info(capitals.get('China')); // Beijing
```

Maps are the preferred container for dynamic key-based lookups.

## Choosing the Right Collection

Pick a collection type according to the shape of the data:

- Use `T[]` for ordered data.
- Use `Set<T>` for unique values.
- Use `Map<K, V>` for keyed associations.

## ArkTS Notes

ArkTS does not support indexed signatures such as `[key: string]: valueType` in interfaces, and it does not encourage using plain object literals as dictionaries. Prefer a typed `Map` instead:

```typescript
let counters: Map<string, number> = new Map<string, number>();
counters.set('views', 10);
counters.set('likes', 3);
```

ArkTS also does not support `for...in` for iterating over object properties. Use `for...of`, array indexing, or explicit map APIs.
