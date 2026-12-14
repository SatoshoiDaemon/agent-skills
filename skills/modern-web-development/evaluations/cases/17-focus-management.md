# Case 17: Preserve and restore focus

## User request
When this panel opens, focus its first meaningful control. When it closes or the route changes, move focus to a sensible place without trapping users.

## Observable acceptance
- Opening places focus where the user can proceed and announces context meaningfully.
- Closing returns focus to the invoker or a logical successor if it still exists.
- Route change announces/focuses new content context where appropriate and does not leave focus on a removed node.
- Tab order remains predictable and no hidden/outgoing content remains tabbable.
- Keyboard users can dismiss and continue without a pointer.

## Validation
Automate activeElement and keyboard paths, including removed invoker and rapid open/close. Manually check screen-reader context for the route/panel behavior. Accept multiple focus models when they match the interaction contract.

