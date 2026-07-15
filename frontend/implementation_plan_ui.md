# UI Redesign based on Video Instructions

The user provided a screenshot from the instruction video which shows a very specific UI design for the "Log HCP Interaction" screen. The current implementation is a dark-themed, custom design, which needs to be completely overhauled to match the provided screenshot.

## Proposed Changes

### Frontend CSS (`src/index.css`)
- **[MODIFY]** Change the entire color palette from dark mode to a clean, light mode with white backgrounds and gray text.
- **[MODIFY]** Update the primary accent color to match the specific blue used in the screenshot (approx `#0066ff`).
- **[MODIFY]** Adjust form input styles to have subtle gray borders, rounded corners, and clean typography.
- **[MODIFY]** Remove the glowing and glass-morphism effects. Use flat designs with subtle shadows.

### Components
- **[MODIFY] `src/components/LogInteraction/LogInteractionPage.jsx`**:
  - Remove the tab toggle.
  - Implement a simple 2-column flex or grid layout (approx 60% form, 40% chat).

- **[MODIFY] `src/components/LogInteraction/StructuredForm.jsx`**:
  - Update the header to "Log HCP Interaction".
  - Reorganize fields to exactly match the screenshot:
    - Row 1: `HCP Name` (Select/Search) & `Interaction Type` (Dropdown).
    - Row 2: `Date` & `Time`.
    - Row 3: `Attendees` (Text input).
    - Row 4: `Topics Discussed` (Textarea).
  - Add the `🎙️ Summarize from Voice Note (Requires Consent)` button below Topics Discussed.
  - Add the `Materials Shared / Samples Distributed` section with a "Search/Add" button.

- **[MODIFY] `src/components/ChatInterface/ChatPanel.jsx` & `ChatInput.jsx`**:
  - Update the header to "🤖 AI Assistant" and subtitle "Log interaction details here via chat".
  - Add the initial AI message matching the screenshot: *"Log interaction details here (e.g., 'Met Dr. Smith, discussed Prodo-X efficacy, positive sentiment, shared brochure') or ask for help."*
  - Update the input placeholder to *"Describe interaction..."*.
  - Update the send button to be a blue button with the text "A Log" (as seen in the screenshot, or similar icon).

## Verification Plan
1. Apply the changes to the React components and CSS.
2. Check the UI locally (via the running Vite server) to ensure it closely mirrors the provided screenshot.
