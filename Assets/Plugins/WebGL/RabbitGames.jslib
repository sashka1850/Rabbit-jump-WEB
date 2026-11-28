mergeInto(LibraryManager.library, {
  RabbitGamesInit: function () {
    var state = window.rabbitGames = { sdk: null, ready: false, playing: false };
    var platformPaused = false;
    function syncPause() {
      SendMessage('RabbitGamesBridge', 'SetBrowserPause',
        document.hidden || platformPaused ? 1 : 0);
    }
    document.addEventListener('visibilitychange', syncPause);
    syncPause();
    var script = document.createElement('script');
    script.src = '/sdk.js';
    script.onerror = function () { console.warn('Yandex Games SDK unavailable'); };
    script.onload = function () {
      YaGames.init().then(function (sdk) {
        state.sdk = sdk;
        sdk.on('game_api_pause', function () { platformPaused = true; syncPause(); });
        sdk.on('game_api_resume', function () { platformPaused = false; syncPause(); });
        if (state.ready) sdk.features.LoadingAPI.ready();
        if (state.playing) sdk.features.GameplayAPI.start();
      }).catch(function (err) { console.error('YaGames.init', err); });
    };
    document.head.appendChild(script);
  },
  RabbitGamesReady: function () {
    var s = window.rabbitGames;
    if (!s.ready && s.sdk) s.sdk.features.LoadingAPI.ready();
    s.ready = true;
  },
  RabbitGamesPlaying: function (value) {
    var s = window.rabbitGames;
    s.playing = !!value;
    if (s.sdk) {
      if (value) s.sdk.features.GameplayAPI.start();
      else s.sdk.features.GameplayAPI.stop();
    }
  }
});
