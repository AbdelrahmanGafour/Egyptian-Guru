// يطبق الوضع المحفوظ قبل رسم الصفحة
(function () {
  var t;
  try { t = localStorage.getItem('theme'); } catch (e) {}
  t = t || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  document.documentElement.dataset.theme = t;
})();
