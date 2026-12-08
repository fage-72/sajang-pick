/* 사장픽 — 필터, 작은 인터랙션 */
(function () {
  'use strict';

  // 홈: 카테고리 필터
  var chips = document.querySelectorAll('[data-filter]');
  var cards = document.querySelectorAll('[data-cat]');
  var counter = document.getElementById('guide-count');

  if (chips.length && cards.length) {
    var apply = function (key) {
      var shown = 0;
      cards.forEach(function (card) {
        var match = key === 'all' || card.getAttribute('data-cat') === key;
        card.classList.toggle('is-hidden', !match);
        if (match) shown++;
      });
      chips.forEach(function (chip) {
        chip.setAttribute('aria-pressed', String(chip.getAttribute('data-filter') === key));
      });
      if (counter) counter.textContent = String(shown);
    };

    chips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        apply(chip.getAttribute('data-filter'));
      });
    });
  }

  // h2에 앵커 id가 있으면 목차 이동 시 헤더 높이만큼 여백
  document.documentElement.style.setProperty('--header-h', '62px');
})();
