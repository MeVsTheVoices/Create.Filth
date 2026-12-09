function registerBrasswaterBackup() {
  if (!Platform.isLoaded('fastasyncworldsave')) return
  const SaveQueue = Java.loadClass('com.fastasyncworldsave.FastAsyncWorldSave')
  const Future = Java.loadClass('java.util.concurrent.CompletableFuture')
  const Functions = Java.loadClass('java.util.function.Function')
  const TimeUnit = Java.loadClass('java.util.concurrent.TimeUnit')
  NativeEvents.onEvent('dev.ftb.mods.ftbbackups.api.event.BackupEvent$Pre', event => {
    // Backups 3 has paused new world saves, but the upstream single writer may still be renaming files.
    Future.completedFuture(true).thenApplyAsync(Functions.identity(), SaveQueue.threadPool).get(60, TimeUnit.SECONDS)
  })
}
registerBrasswaterBackup()
