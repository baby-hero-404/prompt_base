# Platform Channels and Native Interop

Use only when no maintained plugin on pub.dev does the job (check first; adding a plugin is a dependency, so ask).

## Pick the mechanism

| Need | Use |
|---|---|
| Call native code, get one result | `MethodChannel` |
| Stream native events (sensors, connectivity) | `EventChannel` |
| Many typed calls, or both platforms evolve together | `pigeon` (generates typed Dart, Kotlin, Swift; removes string method names) |
| Call a C library synchronously | `dart:ffi` (`ffigen`) |
| Embed a native view | `PlatformView` (costly; prefer a Flutter widget) |

## MethodChannel rules

- Channel name is reverse-DNS and unique: `com.example.app/battery`. Keep it in one constant shared by tests.
- Wrap the channel in a small service class; widgets never call `invokeMethod` directly.
- Handle all three failures: `PlatformException` (native error), `MissingPluginException` (not implemented on this platform, including tests), and a null result.
- Arguments and results use the standard codec types only (`null`, `bool`, `int`, `double`, `String`, `List`, `Map`, typed data). Convert models to maps at the boundary.
- Native handlers run on the platform main thread: move heavy work to a background thread/queue and reply from there (`result.success` is thread-safe on Android; on iOS reply on the main thread).
- Call `result.notImplemented()` for unknown methods; never leave a call without a reply, or the Dart future never completes.

```dart
class BatteryService {
  static const _channel = MethodChannel('com.example.app/battery');

  Future<int?> level() async {
    try {
      return await _channel.invokeMethod<int>('getBatteryLevel');
    } on PlatformException {
      return null;
    } on MissingPluginException {
      return null; // unsupported platform or widget test
    }
  }
}
```

## EventChannel rules

- Cancel the native listener in `onCancel`; a leaked sink keeps the sensor running.
- On the Dart side use `receiveBroadcastStream()` through a `StreamProvider` or `StreamBuilder`, and handle `onError`.

## Testing

```dart
TestWidgetsFlutterBinding.ensureInitialized();
TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
    .setMockMethodCallHandler(channel, (call) async => 87);
```

Reset the handler (`null`) in `tearDown`. Test the Dart service with mocks; test native code with Kotlin/Swift unit tests.

## Review checklist

- [ ] A maintained plugin was checked first
- [ ] One typed service wraps the channel
- [ ] All failure paths return a defined value
- [ ] Native side replies exactly once per call and never blocks the main thread
- [ ] Listeners and sinks are cancelled
