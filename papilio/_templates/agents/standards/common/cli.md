# CLI behavior and presentation

- Make help, arguments, validation errors and exit statuses predictable. Keep
  diagnostics and transient progress on stderr. Write the requested result to
  stdout. When offering machine output, such as `--output=json`, keep its fields
  stable and free of decoration. Avoid prompting unattended commands.
- Use human-readable output where it helps the operation. Enable color or live
  progress only for the appropriate stream and terminal, honor explicit choices
  and `NO_COLOR`, and provide readable redirected output. Use a full interactive
  UI when the workflow needs interaction such as selection or navigation.
- Keep the command responsible for parsing and rendering. Let it call the same
  typed operation other callers can use. Test arguments, stdout and stderr,
  exit status and cancellation through the real command when those behaviors
  form part of the public interface.

[Command Line Interface Guidelines](https://clig.dev/) · [NO_COLOR](https://no-color.org/)
