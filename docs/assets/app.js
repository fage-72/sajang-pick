/* 사장픽 — 카테고리 필터, 작은 인터랙션 */
(function () {
  'use strict';

  // 홈: 카테고리 필터 (대분류 + 세부 카테고리)
  var chips = document.querySelectorAll('[data-filter]');
  var cards = document.querySelectorAll('[data-cats]');
  var counter = document.getElementById('guide-count');

  if (chips.length && cards.length) {
    var tokenOf = function (card) {
      return (card.getAttribute('data-cats') || '').split(/\s+/);
    };

    var apply = function (key, syncHash) {
      var shown = 0;
      cards.forEach(function (card) {
        var match = key === 'all' || tokenOf(card).indexOf(key) !== -1;
        card.classList.toggle('is-hidden', !match);
        if (match) shown++;
      });
      chips.forEach(function (chip) {
        chip.setAttribute('aria-pressed', String(chip.getAttribute('data-filter') === key));
      });
      if (counter) counter.textContent = String(shown);
      if (syncHash && window.history && window.history.replaceState) {
        window.history.replaceState(null, '', key === 'all' ? '#' : '#' + key);
      }
    };

    chips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        apply(chip.getAttribute('data-filter'), true);
      });
    });

    // 그룹 라벨을 눌러도 해당 대분류 전체가 보이게
    document.querySelectorAll('.chip-label[data-group]').forEach(function (label) {
      label.addEventListener('click', function () {
        apply(label.getAttribute('data-group'), true);
      });
    });

    // 주소의 #food, #food-korean 같은 앵커로 들어오면 그 필터를 적용
    var hash = (window.location.hash || '').replace('#', '');
    if (hash && document.querySelector('[data-filter="' + hash + '"]')) {
      apply(hash, false);
    }
  }

  document.documentElement.style.setProperty('--header-h', '62px');
  // 앵커 이동 시 스티키 헤더에 제목이 가리지 않도록
  document.querySelectorAll('#food, #guides, #quick').forEach(function (el) {
    el.style.scrollMarginTop = '78px';
  });

  // 제휴 문의 배너: 이메일 주소 복사
  document.querySelectorAll('[data-copy]').forEach(function (btn) {
    var label = btn.querySelector('.copy-label');
    var timer = null;
    var done = function () {
      btn.classList.add('is-copied');
      if (label) {
        label.textContent = '복사됨';
        clearTimeout(timer);
        timer = setTimeout(function () {
          label.textContent = '복사';
          btn.classList.remove('is-copied');
        }, 1800);
      }
    };
    var fallback = function (text) {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'absolute';
      ta.style.left = '-9999px';
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand('copy'); done(); } catch (e) { /* no-op */ }
      document.body.removeChild(ta);
    };
    btn.addEventListener('click', function () {
      var text = btn.getAttribute('data-copy') || '';
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () { fallback(text); });
      } else {
        fallback(text);
      }
    });
  });
})();
