# Changelog

## 0.1.4

- A limit whose reset time has passed keeps its last reading until CLIProxy records a new one. Its usage sensor reads unknown and the panel shows it as waiting for new usage.
- The reset event fires on the first reading of the new window, with that reading's percent, instead of when the reset time passes.
- An account out on a full limit stays out until a new reading shows it has usage, so the usage-restored event no longer fires early.
- An account keeps its last reading while CLIProxy's quota history has none for it, until the add-on restarts.
- Restart Home Assistant straight after this update. Until it restarts, the previous integration fires a reset event every minute for each limit that is past its reset time.

## 0.1.3

- Usage-back time is the later of a quota cooldown and a full window's reset.
- The add-on keeps retrying discovery and the restart notice while Supervisor is unreachable.
- An account whose device was deleted gets its entities back when it returns.

## 0.1.2

- Only account-wide limits put an account out of usage. A full model or Codex code-review limit no longer does.
- A limit whose reset time has passed reads 0%, and the reset event fires when that time passes, even without a new reading from CLIProxy.
- Codex code-review and per-model limits get their own sensors and window names.
- The integration picks up a new add-on address or token when the add-on is reinstalled or moved.
- Removed accounts' devices can be deleted.
- The panel shows a Codex account running on credits as **Using credits**, and shows provider errors as plain messages.
- The restart notice is retried until Home Assistant receives it, and the add-on keeps serving when Supervisor is unreachable.

## 0.1.1

- Run the server as the container entrypoint, so it keeps the Supervisor token and can announce itself.

## 0.1.0

- Sidebar panel with each CLIProxy account's usage limits, reset times and cooldowns.
- Installs the CLIProxy integration and announces itself so Home Assistant discovers it.
