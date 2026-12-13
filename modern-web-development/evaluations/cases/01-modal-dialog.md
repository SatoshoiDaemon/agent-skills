# Case 01: Accessible modal dialog

## User request
Add a confirmation dialog to the existing destructive action. It must support keyboard and touch users and return focus to the initiating control when dismissed.

## Observable acceptance
- The UI exposes one modal dialog with an accessible name and clear cancel/confirm actions.
- Opening places focus in an intentional location; Tab navigation stays within the modal while modal.
- Escape and an explicit cancel action close it; background content cannot be operated.
- Closing restores focus to the invoker or a logical successor.
- Confirm performs the requested action once; cancel performs no destructive action.
- A nonmodal or scripted fallback, if needed for a declared target, preserves the same user task.

## Validation
Playwright role/name, keyboard, focus, and action assertions in each target engine; manual screen-reader pass for shipped custom behavior. Accept any implementation that satisfies the contract.

