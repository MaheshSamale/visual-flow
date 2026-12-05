# Visual design and proof of concept

## Design from the teaching point

Each visual should make one spoken concept easier to understand. Choose a scene pattern that serves that concept; do not add motion only to make the frame busy. Keep the presenter visible when their expression, gesture, or delivery carries meaning. Keep essential text within the configured safe area and large enough to read on a phone.

## Reusable scene patterns

| Pattern | Useful for | Composition and motion |
|---|---|---|
| Presenter with concept card | Introductions and emphasis | Preserve the source crop; place one concise idea beside or below the face; reveal the card once and hold it while explained. |
| Code focus | Explaining a short operation | Show only the relevant lines, highlight the line being discussed, and keep surrounding syntax legible. Verify code against supplied material. |
| Terminal walkthrough | Commands and output | Separate prompt, command, and result; reveal in speech order; never imply a command was run unless it was. |
| Recreated product UI | Explaining an interface | Label it as a recreation unless the actual interface was supplied or inspected. Match only verified labels and behavior. |
| Architecture diagram | Components and boundaries | Use named nodes, directional connectors, and a visible start/end; animate one relationship at a time. |
| Data flow | Requests, events, or transformations | Keep direction consistent and show where data changes; use labels as well as color. |
| Caption emphasis | A key term or short phrase | Preserve complete captions; emphasize only a few words at a time and do not cover the face or important UI. |
| Transition bridge | A real change in topic or space | Use a brief dissolve, slide, or shape movement that reflects the edit; avoid transitions that obscure timing or meaning. |

## Proof-of-concept review

Start from [the visual-system template](../templates/visual-system.json) and adapt it to the user's request. The [self-contained HTML preview](../templates/visual-proof-of-concept.html) demonstrates a vertical presenter/code/diagram composition with clearly marked placeholders. It is a design review artifact, not a rendered video and not evidence that a real interface, footage, or animation has been produced.

Present one representative scene with the chosen typography, palette, presenter placement, code or UI treatment, movement, and transition. State which content or media remains placeholder. Ask for explicit approval before applying the visual system across the full edit, and record the approved version in production state.

## Fidelity and readability

- Keep spoken dialogue verbatim unless the user approves a rewrite; synchronize visual reveals to the supplied timing evidence.
- Do not invent product UI, API behavior, metrics, or technical claims.
- Preserve the source voice and meaningful room audio; visual music cues are not permission to add a soundtrack.
- Pair color with labels or shapes so meaning survives color-vision differences.
- Avoid flashing and respect reduced-motion preferences in browser-based previews.
- Keep asset provenance and license information in the project asset log.
