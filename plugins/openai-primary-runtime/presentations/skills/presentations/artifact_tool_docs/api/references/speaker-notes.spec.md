# Speaker Notes

Speaker notes live on `slide.speakerNotes`.

## Set Text

```ts
const speakerNotes = slide.speakerNotes;
speakerNotes.text = notesText;
const savedText = speakerNotes.text;
```

## Notes Text Inline Type

```ts
type NotesTextValue = string | string[] | StructuredTextInput;

type TextRunInput = {
  run: string;
  style?: { bold?: boolean; italic?: boolean; fontSize?: string; color?: FillConfig };
  textStyle?: TextRunInput["style"]; // Compatibility alias.
};
```

## Visibility And Clearing

```ts
speakerNotes.setVisible(visible);
const visibleState = speakerNotes.isVisible();
speakerNotes.clear();
```

## Cookbook

```ts
// Plain-text presenter notes.
slide.speakerNotes.text = [
  "Open with the customer problem, not the feature list.",
  "Call out the chart source before discussing the slope.",
  "Pause for questions before the implementation timeline.",
];
slide.speakerNotes.setVisible(true);
```

For formatted notes, pass paragraph objects throughout the array, including a
separate `{runs: []}` for each blank line. Mixing raw strings into that array
can turn formatted paragraphs into the literal text `[object Object]` on export.

```ts
// Append without deleting imported notes.
slide.speakerNotes.append("\nFollow-up: confirm launch date with PM.");
```
