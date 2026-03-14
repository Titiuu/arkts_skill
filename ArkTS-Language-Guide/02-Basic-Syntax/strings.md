# Strings

Work with text by using the `string` type, string literals, and common string operations.

Strings in ArkTS represent immutable text values. You can store them in constants or variables, combine them with other strings, compare them, and pass them to functions just like any other value.

## String Literals

Use double quotes to write a string literal:

```typescript
let title: string = 'ArkTS Guide';
let greeting: string = "Hello, world";
```

ArkTS accepts both single-quoted and double-quoted string literals. A string literal can be assigned directly when the expected type is `string`.

## Multiline Strings

Use template literals when a string spans multiple lines:

```typescript
let message: string = `ArkTS keeps
types explicit
and code predictable.`;
```

Line breaks inside the template literal become part of the string value.

## Concatenation and Interpolation

Combine strings with `+`:

```typescript
let firstName: string = 'Ada';
let lastName: string = 'Lovelace';
let fullName: string = firstName + ' ' + lastName;
```

Use template literals to interpolate values:

```typescript
let language: string = 'ArkTS';
let version: number = 1;
let summary: string = `${language} lesson ${version}`;
```

Interpolation is often clearer than repeated `+` operations when the result contains several values.

## Common Operations

ArkTS strings support common operations such as measuring length and selecting a substring:

```typescript
let word: string = 'Harmony';
let size: number = word.length;
let prefix: string = word.substring(0, 3);

console.info(size);   // 7
console.info(prefix); // Har
```

You can also change case:

```typescript
let source: string = 'ArkTS';
console.info(source.toLowerCase()); // arkts
console.info(source.toUpperCase()); // ARKTS
```

## Comparing Strings

String comparison uses the usual comparison operators:

```typescript
let expected: string = 'ok';
let actual: string = 'ok';

if (expected === actual) {
  console.info('Matched');
}
```

Prefer `===` and `!==` for equality checks.

## ArkTS Notes

ArkTS keeps string handling close to TypeScript and JavaScript, but operator semantics are stricter in some places. In particular, unary numeric operators do not coerce strings:

```typescript
let text: string = '42';
// let value = +text; // Not supported in ArkTS

let value: number = Number.parseInt(text);
console.info(value); // 42
```

When converting between text and numbers, use an explicit API instead of relying on implicit coercion.
