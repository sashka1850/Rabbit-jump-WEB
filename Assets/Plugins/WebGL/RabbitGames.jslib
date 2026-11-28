mergeInto(LibraryManager.library, {
  RabbitGamesInit: function () {
    var state = window.rabbitGames = { sdk: null, ready: false, playing: false };
    var platformPaused = false;
    var bannerQueue = Promise.resolve();
    state.updateBanner = function () {
      bannerQueue = bannerQueue.then(function () {
        var adv = state.sdk && state.sdk.adv;
        if (!adv || !adv.showBannerAdv || !adv.hideBannerAdv) return;
        return state.playing ? adv.showBannerAdv() : adv.hideBannerAdv();
      }).catch(function (error) { console.warn('Yandex banner:', error); });
    };
    function syncPause() {
      SendMessage('RabbitGamesBridge', 'SetBrowserPause',
        document.hidden || platformPaused ? 1 : 0);
    }
    document.addEventListener('visibilitychange', syncPause);
    syncPause();
    var canvas = Module.canvas;
    canvas.addEventListener('contextmenu', function (event) { event.preventDefault(); });
    window.addEventListener('keydown', function (event) {
      if (event.code === 'Space' && (event.target === canvas || event.target === document.body))
        event.preventDefault();
    });
    function language(value) {
      SendMessage('RabbitGamesBridge', 'SetLanguage', value || 'ru');
    }
    function fallback() { language(navigator.language); }
    var timeout = setTimeout(fallback, 5000);
    var script = document.createElement('script');
    script.src = '/sdk.js';
    script.onerror = function () { clearTimeout(timeout); fallback(); };
    script.onload = function () {
      YaGames.init().then(function (sdk) {
        clearTimeout(timeout);
        state.sdk = sdk;
        language(sdk.environment.i18n.lang);
        sdk.on('game_api_pause', function () { platformPaused = true; syncPause(); });
        sdk.on('game_api_resume', function () { platformPaused = false; syncPause(); });
        if (state.ready) sdk.features.LoadingAPI.ready();
        if (state.playing) sdk.features.GameplayAPI.start();
        state.updateBanner();
      }).catch(function (err) { clearTimeout(timeout); fallback(); console.error('YaGames.init', err); });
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
      s.updateBanner();
    }
  },
  RabbitRewardAvailable: function () {
    var s = window.rabbitGames;
    return s && s.sdk && s.sdk.adv && typeof s.sdk.adv.showRewardedVideo === 'function' ? 1 : 0;
  },
  RabbitRewardShow: function (name) {
    var receiver = UTF8ToString(name);
    var earned = false, done = false;
    function finish(result) {
      if (done) return;
      done = true;
      SendMessage(receiver, 'RewardFinished', result);
    }
    try {
      var request = window.rabbitGames.sdk.adv.showRewardedVideo({ callbacks: {
        onRewarded: function () { earned = true; },
        onClose: function () { finish(earned ? 1 : 0); },
        onError: function () { finish(2); }
      }});
      if (request && request.catch) request.catch(function () { finish(2); });
    } catch (error) { finish(2); }
  }
});
